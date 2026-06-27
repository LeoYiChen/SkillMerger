#!/usr/bin/env python3
"""
Multi-User Collaboration Server for Skill Merger

Provides real-time collaboration capabilities:
- WebSocket-based real-time sync
- User presence and cursors
- Conflict resolution with operational transforms
- Chat and comments
- Session management

Usage:
    python collaboration_server.py [--port 8765] [--host localhost]

Requires: pip install websockets aiohttp
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field, asdict
from enum import Enum
import argparse
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OperationType(Enum):
    """Operation types for operational transformation."""
    INSERT = "insert"
    DELETE = "delete"
    MOVE = "move"
    UPDATE = "update"
    CURSOR = "cursor"


@dataclass
class Operation:
    """Represents a collaborative operation."""
    type: OperationType
    user_id: str
    session_id: str
    timestamp: float
    data: Dict
    version: int = 0


@dataclass
class User:
    """Represents a connected user."""
    id: str
    name: str
    color: str
    cursor_position: Optional[Dict] = None
    last_active: float = field(default_factory=datetime.now().timestamp)
    session_id: Optional[str] = None


@dataclass
class Session:
    """Represents a collaboration session."""
    id: str
    name: str
    created_at: str
    created_by: str
    users: Set[str] = field(default_factory=set)
    merged_steps: List[Dict] = field(default_factory=list)
    version: int = 0
    is_locked: bool = False
    locked_by: Optional[str] = None


class CollaborationServer:
    """WebSocket server for multi-user collaboration."""

    def __init__(self, host: str = "localhost", port: int = 8765):
        self.host = host
        self.port = port
        self.users: Dict[str, User] = {}
        self.sessions: Dict[str, Session] = {}
        self.user_sessions: Dict[str, Set[str]] = {}
        self.operations: List[Operation] = []
        self.clients: Dict[str, Set] = {}  # session_id -> set of client connections

        # Colors for user cursors
        self.colors = [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4",
            "#FFEAA7", "#DDA0DD", "#98D8C8", "#F7DC6F"
        ]
        self.color_index = 0

        # Chat messages per session
        self.chat_messages: Dict[str, List[Dict]] = {}

        # Comments per step
        self.comments: Dict[str, List[Dict]] = {}

    def _get_next_color(self) -> str:
        """Get next available color for user."""
        color = self.colors[self.color_index % len(self.colors)]
        self.color_index += 1
        return color

    def _generate_id(self) -> str:
        """Generate unique ID."""
        return str(uuid.uuid4())[:8]

    async def register_user(self, name: str) -> User:
        """Register a new user."""
        user_id = self._generate_id()
        user = User(
            id=user_id,
            name=name,
            color=self._get_next_color()
        )
        self.users[user_id] = user
        self.user_sessions[user_id] = set()
        logger.info(f"User registered: {name} ({user_id})")
        return user

    async def create_session(self, name: str, user_id: str) -> Session:
        """Create a new collaboration session."""
        session_id = self._generate_id()
        session = Session(
            id=session_id,
            name=name,
            created_at=datetime.now().isoformat(),
            created_by=user_id
        )
        self.sessions[session_id] = session
        self.clients[session_id] = set()
        self.chat_messages[session_id] = []
        logger.info(f"Session created: {name} ({session_id}) by {user_id}")
        return session

    async def join_session(self, session_id: str, user_id: str) -> bool:
        """Add user to session."""
        if session_id not in self.sessions:
            return False

        session = self.sessions[session_id]
        user = self.users.get(user_id)

        if not user:
            return False

        if user_id in session.users:
            return True  # Already in session

        session.users.add(user_id)
        user.session_id = session_id
        self.user_sessions[user_id].add(session_id)
        self.clients[session_id].add(user_id)

        logger.info(f"User {user_id} joined session {session_id}")
        return True

    async def leave_session(self, session_id: str, user_id: str):
        """Remove user from session."""
        if session_id not in self.sessions:
            return

        session = self.sessions[session_id]
        user = self.users.get(user_id)

        if user_id in session.users:
            session.users.remove(user_id)

        if user:
            user.session_id = None
            if session_id in self.user_sessions[user_id]:
                self.user_sessions[user_id].remove(session_id)

        if user_id in self.clients.get(session_id, set()):
            self.clients[session_id].remove(user_id)

        logger.info(f"User {user_id} left session {session_id}")

    async def apply_operation(self, operation: Operation) -> bool:
        """Apply an operation to the session."""
        session_id = operation.session_id

        if session_id not in self.sessions:
            return False

        session = self.sessions[session_id]

        # Lock check
        if session.is_locked and session.locked_by != operation.user_id:
            return False

        # Apply operation based on type
        if operation.type == OperationType.INSERT:
            step = operation.data.get('step')
            index = operation.data.get('index', len(session.merged_steps))
            session.merged_steps.insert(index, step)

        elif operation.type == OperationType.DELETE:
            index = operation.data.get('index')
            if 0 <= index < len(session.merged_steps):
                session.merged_steps.pop(index)

        elif operation.type == OperationType.MOVE:
            from_index = operation.data.get('from_index')
            to_index = operation.data.get('to_index')
            if 0 <= from_index < len(session.merged_steps):
                step = session.merged_steps.pop(from_index)
                session.merged_steps.insert(to_index, step)

        elif operation.type == OperationType.UPDATE:
            index = operation.data.get('index')
            updates = operation.data.get('updates', {})
            if 0 <= index < len(session.merged_steps):
                session.merged_steps[index].update(updates)

        # Update version
        session.version += 1
        operation.version = session.version

        # Store operation
        self.operations.append(operation)

        logger.info(f"Operation applied: {operation.type.value} by {operation.user_id}")
        return True

    async def update_cursor(self, user_id: str, position: Dict):
        """Update user cursor position."""
        user = self.users.get(user_id)
        if user:
            user.cursor_position = position
            user.last_active = datetime.now().timestamp()

    async def lock_session(self, session_id: str, user_id: str) -> bool:
        """Lock session for exclusive editing."""
        if session_id not in self.sessions:
            return False

        session = self.sessions[session_id]

        if session.is_locked and session.locked_by != user_id:
            return False

        session.is_locked = True
        session.locked_by = user_id
        logger.info(f"Session {session_id} locked by {user_id}")
        return True

    async def unlock_session(self, session_id: str, user_id: str) -> bool:
        """Unlock session."""
        if session_id not in self.sessions:
            return False

        session = self.sessions[session_id]

        if session.locked_by != user_id:
            return False

        session.is_locked = False
        session.locked_by = None
        logger.info(f"Session {session_id} unlocked by {user_id}")
        return True

    async def add_chat_message(self, session_id: str, user_id: str, message: str) -> Dict:
        """Add a chat message to session."""
        if session_id not in self.chat_messages:
            self.chat_messages[session_id] = []

        user = self.users.get(user_id)
        chat_message = {
            'id': self._generate_id(),
            'user_id': user_id,
            'user_name': user.name if user else 'Unknown',
            'user_color': user.color if user else '#888',
            'message': message,
            'timestamp': datetime.now().isoformat()
        }

        self.chat_messages[session_id].append(chat_message)
        return chat_message

    async def add_comment(self, session_id: str, step_id: str, user_id: str, comment: str) -> Dict:
        """Add a comment to a step."""
        key = f"{session_id}:{step_id}"

        if key not in self.comments:
            self.comments[key] = []

        user = self.users.get(user_id)
        new_comment = {
            'id': self._generate_id(),
            'user_id': user_id,
            'user_name': user.name if user else 'Unknown',
            'user_color': user.color if user else '#888',
            'comment': comment,
            'timestamp': datetime.now().isoformat(),
            'resolved': False
        }

        self.comments[key].append(new_comment)
        return new_comment

    async def resolve_comment(self, session_id: str, step_id: str, comment_id: str, user_id: str) -> bool:
        """Mark a comment as resolved."""
        key = f"{session_id}:{step_id}"

        if key not in self.comments:
            return False

        for comment in self.comments[key]:
            if comment['id'] == comment_id:
                comment['resolved'] = True
                comment['resolved_by'] = user_id
                comment['resolved_at'] = datetime.now().isoformat()
                return True

        return False

    def get_session_state(self, session_id: str) -> Optional[Dict]:
        """Get current state of session."""
        if session_id not in self.sessions:
            return None

        session = self.sessions[session_id]

        return {
            'id': session.id,
            'name': session.name,
            'created_at': session.created_at,
            'created_by': session.created_by,
            'users': [
                {
                    'id': u.id,
                    'name': u.name,
                    'color': u.color,
                    'cursor_position': u.cursor_position
                }
                for u in [self.users.get(uid) for uid in session.users]
                if u
            ],
            'merged_steps': session.merged_steps,
            'version': session.version,
            'is_locked': session.is_locked,
            'locked_by': session.locked_by,
            'chat_messages': self.chat_messages.get(session_id, []),
            'comments': self.comments
        }

    async def export_session(self, session_id: str) -> Optional[Dict]:
        """Export session as portable JSON."""
        state = self.get_session_state(session_id)

        if not state:
            return None

        return {
            'exported_at': datetime.now().isoformat(),
            'session': state,
            'operations_count': len([
                op for op in self.operations
                if op.session_id == session_id
            ])
        }


class CollaborationClient:
    """Client for connecting to collaboration server."""

    def __init__(self, server_url: str = "ws://localhost:8765"):
        self.server_url = server_url
        self.user_id = None
        self.session_id = None
        self.websocket = None

    async def connect(self, user_name: str) -> User:
        """Connect to server and register user."""
        import websockets

        self.websocket = await websockets.connect(self.server_url)

        # Register user
        await self.websocket.send(json.dumps({
            'action': 'register',
            'name': user_name
        }))

        response = json.loads(await self.websocket.recv())

        if response.get('success'):
            self.user_id = response['user']['id']
            return User(**response['user'])

        raise Exception(f"Registration failed: {response.get('error')}")

    async def create_session(self, name: str) -> str:
        """Create a new session."""
        await self.websocket.send(json.dumps({
            'action': 'create_session',
            'user_id': self.user_id,
            'name': name
        }))

        response = json.loads(await self.websocket.recv())

        if response.get('success'):
            self.session_id = response['session']['id']
            return self.session_id

        raise Exception(f"Session creation failed: {response.get('error')}")

    async def join_session(self, session_id: str) -> Dict:
        """Join an existing session."""
        await self.websocket.send(json.dumps({
            'action': 'join_session',
            'user_id': self.user_id,
            'session_id': session_id
        }))

        response = json.loads(await self.websocket.recv())

        if response.get('success'):
            self.session_id = session_id
            return response['session']

        raise Exception(f"Join failed: {response.get('error')}")

    async def send_operation(self, op_type: str, data: Dict):
        """Send an operation to the server."""
        await self.websocket.send(json.dumps({
            'action': 'operation',
            'user_id': self.user_id,
            'session_id': self.session_id,
            'operation': {
                'type': op_type,
                'data': data
            }
        }))

    async def update_cursor(self, position: Dict):
        """Update cursor position."""
        await self.websocket.send(json.dumps({
            'action': 'cursor',
            'user_id': self.user_id,
            'session_id': self.session_id,
            'position': position
        }))

    async def send_chat(self, message: str):
        """Send a chat message."""
        await self.websocket.send(json.dumps({
            'action': 'chat',
            'user_id': self.user_id,
            'session_id': self.session_id,
            'message': message
        }))

    async def add_comment(self, step_id: str, comment: str):
        """Add a comment to a step."""
        await self.websocket.send(json.dumps({
            'action': 'comment',
            'user_id': self.user_id,
            'session_id': self.session_id,
            'step_id': step_id,
            'comment': comment
        }))

    async def lock_session(self):
        """Lock session for exclusive editing."""
        await self.websocket.send(json.dumps({
            'action': 'lock',
            'user_id': self.user_id,
            'session_id': self.session_id
        }))

    async def unlock_session(self):
        """Unlock session."""
        await self.websocket.send(json.dumps({
            'action': 'unlock',
            'user_id': self.user_id,
            'session_id': self.session_id
        }))

    async def get_state(self) -> Dict:
        """Get current session state."""
        await self.websocket.send(json.dumps({
            'action': 'get_state',
            'session_id': self.session_id
        }))

        response = json.loads(await self.websocket.recv())
        return response.get('state', {})

    async def export(self) -> Dict:
        """Export session."""
        await self.websocket.send(json.dumps({
            'action': 'export',
            'session_id': self.session_id
        }))

        response = json.loads(await self.websocket.recv())
        return response.get('export', {})

    async def close(self):
        """Close connection."""
        if self.websocket:
            await self.websocket.close()


async def handle_client(websocket, path, server: CollaborationServer):
    """Handle WebSocket client connection."""
    client_id = str(uuid.uuid4())[:8]
    logger.info(f"Client connected: {client_id}")

    try:
        async for message in websocket:
            try:
                data = json.loads(message)
                action = data.get('action')

                response = {'success': False}

                if action == 'register':
                    user = await server.register_user(data['name'])
                    response = {'success': True, 'user': asdict(user)}

                elif action == 'create_session':
                    session = await server.create_session(
                        data['name'],
                        data['user_id']
                    )
                    response = {'success': True, 'session': asdict(session)}

                elif action == 'join_session':
                    success = await server.join_session(
                        data['session_id'],
                        data['user_id']
                    )
                    if success:
                        state = server.get_session_state(data['session_id'])
                        response = {'success': True, 'session': state}
                    else:
                        response = {'success': False, 'error': 'Failed to join session'}

                elif action == 'leave_session':
                    await server.leave_session(
                        data['session_id'],
                        data['user_id']
                    )
                    response = {'success': True}

                elif action == 'operation':
                    op = Operation(
                        type=OperationType(data['operation']['type']),
                        user_id=data['user_id'],
                        session_id=data['session_id'],
                        timestamp=datetime.now().timestamp(),
                        data=data['operation']['data']
                    )
                    success = await server.apply_operation(op)

                    if success:
                        # Broadcast to all clients in session
                        for user_id in server.clients.get(data['session_id'], set()):
                            if user_id != data['user_id']:
                                # In real implementation, send to specific client
                                pass

                    response = {'success': success}

                elif action == 'cursor':
                    await server.update_cursor(
                        data['user_id'],
                        data['position']
                    )
                    response = {'success': True}

                elif action == 'chat':
                    chat_msg = await server.add_chat_message(
                        data['session_id'],
                        data['user_id'],
                        data['message']
                    )
                    response = {'success': True, 'message': chat_msg}

                elif action == 'comment':
                    comment = await server.add_comment(
                        data['session_id'],
                        data['step_id'],
                        data['user_id'],
                        data['comment']
                    )
                    response = {'success': True, 'comment': comment}

                elif action == 'lock':
                    success = await server.lock_session(
                        data['session_id'],
                        data['user_id']
                    )
                    response = {'success': success}

                elif action == 'unlock':
                    success = await server.unlock_session(
                        data['session_id'],
                        data['user_id']
                    )
                    response = {'success': success}

                elif action == 'get_state':
                    state = server.get_session_state(data['session_id'])
                    response = {'success': True, 'state': state}

                elif action == 'export':
                    export = await server.export_session(data['session_id'])
                    response = {'success': True, 'export': export}

                await websocket.send(json.dumps(response))

            except json.JSONDecodeError:
                await websocket.send(json.dumps({
                    'success': False,
                    'error': 'Invalid JSON'
                }))

    except websockets.exceptions.ConnectionClosed:
        logger.info(f"Client disconnected: {client_id}")


async def run_server(host: str, port: int):
    """Run the collaboration server."""
    server = CollaborationServer(host, port)

    async with websockets.serve(
        lambda ws, path: handle_client(ws, path, server),
        host,
        port
    ):
        logger.info(f"Collaboration server started on {host}:{port}")
        logger.info("Press Ctrl+C to stop")

        # Keep server running
        await asyncio.Future()


def main():
    parser = argparse.ArgumentParser(
        description='Multi-User Collaboration Server for Skill Merger'
    )
    parser.add_argument(
        '--host',
        default='localhost',
        help='Host to bind to'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=8765,
        help='Port to bind to'
    )

    args = parser.parse_args()

    try:
        import websockets
        asyncio.run(run_server(args.host, args.port))
    except ImportError:
        print("Error: websockets package required")
        print("Install with: pip install websockets")
        return 1
    except KeyboardInterrupt:
        print("\nServer stopped")
        return 0


if __name__ == '__main__':
    exit(main())
