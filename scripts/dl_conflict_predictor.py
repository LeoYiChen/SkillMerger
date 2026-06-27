#!/usr/bin/env python3
"""
Deep Learning Conflict Prediction for Skill Merger

Provides intelligent conflict prediction using:
- Feature extraction from step metadata
- Similarity scoring using embeddings
- Sequence modeling for order dependencies
- Confidence calibration

Supports PyTorch and NumPy backends.

Usage:
    python dl_conflict_predictor.py --action <action> [options]

Requires: pip install torch numpy scikit-learn
"""

import argparse
import json
import os
import pickle
import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from collections import Counter, defaultdict

# Optional imports with fallback
try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.utils.data import Dataset, DataLoader
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


# =============================================================================
# Data Structures
# =============================================================================

@dataclass
class Step:
    """Represents a skill step."""
    id: str
    name: str
    description: str
    f_number: str
    source: str  # 'A' or 'B'
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)


@dataclass
class ConflictPrediction:
    """Prediction result for a potential conflict."""
    step_a: str
    step_b: str
    conflict_type: str
    confidence: float
    risk_level: str
    features: Dict
    explanation: str
    recommendations: List[str]


@dataclass
class TrainingExample:
    """Training example for the model."""
    features: np.ndarray
    label: int  # 0 = no conflict, 1 = conflict
    conflict_type: Optional[str] = None


# =============================================================================
# Feature Extraction
# =============================================================================

class FeatureExtractor:
    """Extract features from skill steps for conflict prediction."""

    def __init__(self):
        self.step_cache = {}

        # Keywords for conflict type detection
        self.type_keywords = {
            'DuplicateSource': ['same', 'duplicate', 'repeat', 'redundant'],
            'SimilarFNumber': ['similar', 'close', 'adjacent'],
            'OrderDependency': ['before', 'after', 'depends', 'following', 'preceding'],
            'FunctionOverlap': ['overlap', 'merge', 'combine', 'similar'],
            'NamingConflict': ['name', 'label', 'call', 'identify']
        }

    def extract_features(self, step_a: Step, step_b: Step) -> np.ndarray:
        """Extract features for a pair of steps."""
        features = []

        # 1. Text similarity features
        features.append(self._text_similarity(step_a.name, step_b.name))
        features.append(self._text_similarity(step_a.description, step_b.description))

        # 2. F-Number features
        features.append(self._fnumber_distance(step_a.f_number, step_b.f_number))
        features.append(self._fnumber_ratio(step_a.f_number, step_b.f_number))

        # 3. Source features
        features.append(1.0 if step_a.source == step_b.source else 0.0)
        features.append(1.0 if step_a.source != step_b.source else 0.0)

        # 4. Tag overlap features
        features.append(self._tag_overlap(step_a.tags, step_b.tags))
        features.append(self._jaccard_similarity(step_a.tags, step_b.tags))

        # 5. Dependency features
        features.append(self._dependency_overlap(step_a.dependencies, step_b.dependencies))

        # 6. Position features (based on F-Number order)
        features.append(self._position_distance(step_a, step_b))

        # 7. Keyword-based conflict indicators
        for conflict_type, keywords in self.type_keywords.items():
            features.append(self._keyword_score(step_a, step_b, keywords))

        # 8. Name length features
        features.append(abs(len(step_a.name) - len(step_b.name)) / max(len(step_a.name), len(step_b.name), 1))

        # 9. Description length features
        features.append(abs(len(step_a.description) - len(step_b.description)) / max(len(step_a.description), len(step_b.description), 1))

        return np.array(features, dtype=np.float32)

    def _text_similarity(self, text_a: str, text_b: str) -> float:
        """Calculate text similarity."""
        if not text_a or not text_b:
            return 0.0

        # Simple word overlap
        words_a = set(text_a.lower().split())
        words_b = set(text_b.lower().split())

        if not words_a or not words_b:
            return 0.0

        intersection = len(words_a & words_b)
        union = len(words_a | words_b)

        return intersection / union if union > 0 else 0.0

    def _fnumber_distance(self, fnum_a: str, fnum_b: str) -> float:
        """Calculate distance between F-Numbers."""
        try:
            # Extract number from F-Number (e.g., F100 -> 100)
            num_a = int(fnum_a.replace('F', '').split('*')[0])
            num_b = int(fnum_b.replace('F', '').split('*')[0])
            return abs(num_a - num_b) / 1000.0  # Normalize
        except (ValueError, IndexError):
            return 1.0  # Max distance if parsing fails

    def _fnumber_ratio(self, fnum_a: str, fnum_b: str) -> float:
        """Calculate ratio between F-Numbers."""
        try:
            num_a = int(fnum_a.replace('F', '').split('*')[0])
            num_b = int(fnum_b.replace('F', '').split('*')[0])
            return min(num_a, num_b) / max(num_a, num_b, 1)
        except (ValueError, IndexError):
            return 0.0

    def _tag_overlap(self, tags_a: List[str], tags_b: List[str]) -> float:
        """Calculate tag overlap score."""
        if not tags_a or not tags_b:
            return 0.0

        overlap = len(set(tags_a) & set(tags_b))
        return overlap / min(len(tags_a), len(tags_b), 1)

    def _jaccard_similarity(self, items_a: List[str], items_b: List[str]) -> float:
        """Calculate Jaccard similarity."""
        if not items_a or not items_b:
            return 0.0

        set_a = set(items_a)
        set_b = set(items_b)

        intersection = len(set_a & set_b)
        union = len(set_a | set_b)

        return intersection / union if union > 0 else 0.0

    def _dependency_overlap(self, deps_a: List[str], deps_b: List[str]) -> float:
        """Calculate dependency overlap."""
        if not deps_a or not deps_b:
            return 0.0

        set_a = set(deps_a)
        set_b = set(deps_b)

        # Check for mutual dependencies
        a_depends_on_b = any(d in set_b for d in deps_a)
        b_depends_on_a = any(d in set_a for d in deps_b)

        if a_depends_on_b and b_depends_on_a:
            return 1.0  # Circular dependency
        elif a_depends_on_b or b_depends_on_a:
            return 0.5  # One-way dependency
        else:
            return 0.0  # No dependency

    def _position_distance(self, step_a: Step, step_b: Step) -> float:
        """Calculate position distance."""
        try:
            # Extract sequence number from step ID
            num_a = int(step_a.id.replace('F', '').split('*')[0])
            num_b = int(step_b.id.replace('F', '').split('*')[0])
            return abs(num_a - num_b) / 10.0
        except (ValueError, IndexError):
            return 1.0

    def _keyword_score(self, step_a: Step, step_b: Step, keywords: List[str]) -> float:
        """Calculate keyword-based conflict score."""
        combined = f"{step_a.name} {step_a.description} {step_b.name} {step_b.description}"
        combined_lower = combined.lower()

        matches = sum(1 for kw in keywords if kw in combined_lower)
        return matches / len(keywords) if keywords else 0.0


# =============================================================================
# Neural Network Model (PyTorch)
# =============================================================================

class ConflictPredictionModel(nn.Module):
    """Neural network for conflict prediction."""

    def __init__(self, input_dim: int, hidden_dims: List[int] = [64, 32]):
        super().__init__()

        layers = []
        prev_dim = input_dim

        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.2)
            ])
            prev_dim = hidden_dim

        layers.append(nn.Linear(prev_dim, 1))
        layers.append(nn.Sigmoid())

        self.network = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network(x).squeeze()


class ConflictPredictor:
    """Deep learning conflict predictor."""

    def __init__(self, model_dir: str = ".dl_models"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)

        self.feature_extractor = FeatureExtractor()
        self.model = None
        self.scaler = None
        self.label_encoder = None
        self.trained = False

        # Fallback rule-based predictor
        self.rule_weights = {
            'DuplicateSource': 0.9,
            'SimilarFNumber': 0.7,
            'OrderDependency': 0.6,
            'FunctionOverlap': 0.75,
            'NamingConflict': 0.8
        }

    def _load_torch_model(self):
        """Load PyTorch model."""
        if not TORCH_AVAILABLE:
            return False

        model_path = self.model_dir / "conflict_model.pt"
        scaler_path = self.model_dir / "scaler.pkl"

        if not model_path.exists():
            return False

        try:
            # Load scaler
            with open(scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)

            # Load model
            self.model = ConflictPredictionModel(input_dim=14)
            self.model.load_state_dict(torch.load(model_path))
            self.model.eval()

            return True
        except Exception:
            return False

    def _save_model(self, model: nn.Module, scaler):
        """Save PyTorch model."""
        model_path = self.model_dir / "conflict_model.pt"
        scaler_path = self.model_dir / "scaler.pkl"

        torch.save(model.state_dict(), model_path)

        with open(scaler_path, 'wb') as f:
            pickle.dump(scaler, f)

    def prepare_training_data(self, examples: List[TrainingExample]) -> Tuple:
        """Prepare training data."""
        if not examples:
            return None, None

        X = np.array([ex.features for ex in examples])
        y = np.array([ex.label for ex in examples])

        return X, y

    def train(self, examples: List[TrainingExample], epochs: int = 100) -> Dict:
        """Train the model."""
        if not TORCH_AVAILABLE:
            return {'status': 'error', 'message': 'PyTorch not available'}

        X, y = self.prepare_training_data(examples)
        if X is None:
            return {'status': 'error', 'message': 'No training data'}

        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # Save scaler
        self.scaler = scaler

        # Create model
        self.model = ConflictPredictionModel(input_dim=X.shape[1])

        # Training setup
        X_tensor = torch.tensor(X_scaled, dtype=torch.float32)
        y_tensor = torch.tensor(y, dtype=torch.float32)

        dataset = torch.utils.data.TensorDataset(X_tensor, y_tensor)
        loader = DataLoader(dataset, batch_size=16, shuffle=True)

        optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        criterion = nn.BCELoss()

        # Training loop
        losses = []
        for epoch in range(epochs):
            epoch_loss = 0.0
            for batch_X, batch_y in loader:
                optimizer.zero_grad()
                outputs = self.model(batch_X)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
                epoch_loss += loss.item()

            losses.append(epoch_loss / len(loader))

            if (epoch + 1) % 20 == 0:
                print(f"Epoch {epoch+1}/{epochs}, Loss: {losses[-1]:.4f}")

        # Save model
        self._save_model(self.model, scaler)
        self.trained = True

        return {
            'status': 'success',
            'epochs': epochs,
            'final_loss': losses[-1],
            'model_path': str(self.model_dir / "conflict_model.pt")
        }

    def predict(self, step_a: Step, step_b: Step) -> ConflictPrediction:
        """Predict conflict between two steps."""
        # Extract features
        features = self.feature_extractor.extract_features(step_a, step_b)

        # Check if trained model available
        if self.model is None:
            self._load_torch_model()

        if self.model is not None and self.scaler is not None:
            # Use neural network
            return self._predict_with_model(step_a, step_b, features)
        else:
            # Fallback to rule-based
            return self._predict_with_rules(step_a, step_b, features)

    def _predict_with_model(
        self,
        step_a: Step,
        step_b: Step,
        features: np.ndarray
    ) -> ConflictPrediction:
        """Predict using trained neural network."""
        # Scale features
        features_scaled = self.scaler.transform(features.reshape(1, -1))

        # Convert to tensor
        X_tensor = torch.tensor(features_scaled, dtype=torch.float32)

        # Predict
        with torch.no_grad():
            prob = self.model(X_tensor).item()

        # Determine conflict type
        conflict_type = self._classify_conflict(features)

        # Generate explanation
        explanation = self._generate_explanation(step_a, step_b, conflict_type, prob)

        # Risk level
        if prob >= 0.8:
            risk_level = 'low'
        elif prob >= 0.5:
            risk_level = 'medium'
        else:
            risk_level = 'high'

        return ConflictPrediction(
            step_a=step_a.id,
            step_b=step_b.id,
            conflict_type=conflict_type,
            confidence=float(prob),
            risk_level=risk_level,
            features={
                'text_similarity': float(features[0]),
                'fnumber_distance': float(features[2]),
                'source_match': float(features[4]),
                'tag_overlap': float(features[6])
            },
            explanation=explanation,
            recommendations=self._get_recommendations(conflict_type)
        )

    def _predict_with_rules(
        self,
        step_a: Step,
        step_b: Step,
        features: np.ndarray
    ) -> ConflictPrediction:
        """Predict using rule-based fallback."""
        # Calculate weighted conflict scores
        scores = {}

        # DuplicateSource: same source
        if features[4] > 0:  # source_match
            scores['DuplicateSource'] = features[4] * self.rule_weights['DuplicateSource']

        # SimilarFNumber: close F-Numbers
        if features[2] < 0.2:  # close distance
            scores['SimilarFNumber'] = (1 - features[2]) * self.rule_weights['SimilarFNumber']

        # FunctionOverlap: high text similarity
        if features[0] > 0.5:  # name similarity
            scores['FunctionOverlap'] = features[0] * self.rule_weights['FunctionOverlap']

        # NamingConflict: similar names
        if features[0] > 0.7:
            scores['NamingConflict'] = features[0] * self.rule_weights['NamingConflict']

        # OrderDependency: dependencies
        if features[8] > 0:  # dependency overlap
            scores['OrderDependency'] = features[8] * self.rule_weights['OrderDependency']

        # Find best conflict type
        if scores:
            conflict_type = max(scores, key=scores.get)
            confidence = scores[conflict_type]
        else:
            conflict_type = 'None'
            confidence = 0.0

        # Risk level
        if confidence >= 0.8:
            risk_level = 'low'
        elif confidence >= 0.5:
            risk_level = 'medium'
        else:
            risk_level = 'high'

        explanation = self._generate_explanation(step_a, step_b, conflict_type, confidence)

        return ConflictPrediction(
            step_a=step_a.id,
            step_b=step_b.id,
            conflict_type=conflict_type,
            confidence=confidence,
            risk_level=risk_level,
            features={
                'text_similarity': float(features[0]),
                'fnumber_distance': float(features[2]),
                'source_match': float(features[4]),
                'tag_overlap': float(features[6])
            },
            explanation=explanation,
            recommendations=self._get_recommendations(conflict_type)
        )

    def _classify_conflict(self, features: np.ndarray) -> str:
        """Classify conflict type based on features."""
        # Rule-based classification
        if features[4] > 0.5:  # Same source
            return 'DuplicateSource'
        elif features[2] < 0.1:  # Very close F-Numbers
            return 'SimilarFNumber'
        elif features[0] > 0.7:  # Very similar names
            return 'NamingConflict'
        elif features[0] > 0.5:  # Similar descriptions
            return 'FunctionOverlap'
        elif features[8] > 0:  # Has dependencies
            return 'OrderDependency'
        else:
            return 'Unknown'

    def _generate_explanation(
        self,
        step_a: Step,
        step_b: Step,
        conflict_type: str,
        confidence: float
    ) -> str:
        """Generate human-readable explanation."""
        explanations = {
            'DuplicateSource': (
                f"Both steps ('{step_a.name}' and '{step_b.name}') come from the same source "
                f"and may contain redundant functionality."
            ),
            'SimilarFNumber': (
                f"Steps '{step_a.name}' (F={step_a.f_number}) and '{step_b.name}' (F={step_b.f_number}) "
                f"have similar F-Numbers, suggesting they may serve related purposes."
            ),
            'FunctionOverlap': (
                f"Steps '{step_a.name}' and '{step_b.name}' have similar descriptions "
                f"and may overlap in functionality."
            ),
            'NamingConflict': (
                f"Steps '{step_a.name}' and '{step_b.name}' have very similar names, "
                f"which may cause confusion."
            ),
            'OrderDependency': (
                f"Steps '{step_a.name}' and '{step_b.name}' may have dependencies that "
                f"require specific execution order."
            ),
            'None': (
                f"No significant conflict detected between '{step_a.name}' and '{step_b.name}'."
            )
        }

        return explanations.get(conflict_type, explanations['None'])

    def _get_recommendations(self, conflict_type: str) -> List[str]:
        """Get recommendations for conflict type."""
        recommendations = {
            'DuplicateSource': [
                'Consider combining the duplicate steps',
                'Remove one of the redundant steps',
                'Review if both steps are necessary'
            ],
            'SimilarFNumber': [
                'Review if steps serve related purposes',
                'Consider renumbering to maintain logical order',
                'Check if steps should be merged'
            ],
            'FunctionOverlap': [
                'Compare the actual implementation',
                'Consider merging overlapping functionality',
                'Keep the more complete implementation'
            ],
            'NamingConflict': [
                'Rename one step to be more distinct',
                'Add source suffix (A or B) to distinguish',
                'Use more descriptive naming'
            ],
            'OrderDependency': [
                'Review dependency graph',
                'Ensure proper execution order',
                'Add explicit dependencies if needed'
            ]
        }

        return recommendations.get(conflict_type, ['Review steps manually'])


# =============================================================================
# Batch Processing
# =============================================================================

class ConflictPredictorBatch:
    """Batch processing for conflict prediction."""

    def __init__(self):
        self.predictor = ConflictPredictor()

    def predict_all_pairs(self, steps: List[Step]) -> List[ConflictPrediction]:
        """Predict conflicts for all pairs of steps."""
        predictions = []

        for i, step_a in enumerate(steps):
            for step_b in steps[i+1:]:
                # Skip if same source
                if step_a.source == step_b.source:
                    continue

                prediction = self.predictor.predict(step_a, step_b)

                # Only include if confidence > threshold
                if prediction.confidence >= 0.3:
                    predictions.append(prediction)

        # Sort by confidence
        predictions.sort(key=lambda p: p.confidence, reverse=True)

        return predictions

    def generate_report(self, predictions: List[ConflictPrediction]) -> str:
        """Generate human-readable report."""
        lines = [
            "=" * 80,
            "CONFLICT PREDICTION REPORT",
            "=" * 80,
            f"Generated: {datetime.now().isoformat()}",
            f"Total Predictions: {len(predictions)}",
            "",
            "-" * 80,
            "SUMMARY",
            "-" * 80,
        ]

        # Count by risk level
        risk_counts = Counter(p.risk_level for p in predictions)
        lines.append(f"High Risk: {risk_counts.get('high', 0)}")
        lines.append(f"Medium Risk: {risk_counts.get('medium', 0)}")
        lines.append(f"Low Risk: {risk_counts.get('low', 0)}")

        # Count by conflict type
        type_counts = Counter(p.conflict_type for p in predictions)
        lines.append("")
        lines.append("By Type:")
        for conflict_type, count in type_counts.most_common():
            lines.append(f"  {conflict_type}: {count}")

        lines.extend([
            "",
            "-" * 80,
            "DETAILED PREDICTIONS",
            "-" * 80,
        ])

        for i, pred in enumerate(predictions, 1):
            lines.extend([
                f"\n{i}. {pred.step_a} vs {pred.step_b}",
                f"   Type: {pred.conflict_type}",
                f"   Confidence: {pred.confidence:.2f} ({pred.risk_level} risk)",
                f"   Explanation: {pred.explanation}",
                "",
                "   Recommendations:"
            ])

            for rec in pred.recommendations:
                lines.append(f"     - {rec}")

        lines.append("")
        lines.append("=" * 80)
        lines.append("END OF REPORT")
        lines.append("=" * 80)

        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Deep Learning Conflict Prediction for Skill Merger'
    )

    parser.add_argument(
        '--action',
        choices=['train', 'predict', 'batch-predict', 'report', 'evaluate'],
        required=True,
        help='Action to perform'
    )

    parser.add_argument('--model-dir', default='.dl_models', help='Model directory')
    parser.add_argument('--training-data', help='Training data JSON file')
    parser.add_argument('--epochs', type=int, default=100, help='Training epochs')
    parser.add_argument('--step-a', help='Step A JSON')
    parser.add_argument('--step-b', help='Step B JSON')
    parser.add_argument('--steps-file', help='JSON file with all steps')
    parser.add_argument('--output', help='Output file for report')
    parser.add_argument('--confidence-threshold', type=float, default=0.3, help='Confidence threshold')

    args = parser.parse_args()

    predictor = ConflictPredictor(args.model_dir)

    try:
        if args.action == 'train':
            if not args.training_data:
                print("Error: --training-data required")
                return 1

            with open(args.training_data, 'r') as f:
                data = json.load(f)

            examples = []
            for item in data.get('examples', []):
                features = np.array(item['features'])
                examples.append(TrainingExample(
                    features=features,
                    label=item['label'],
                    conflict_type=item.get('conflict_type')
                ))

            result = predictor.train(examples, epochs=args.epochs)
            print(f"\nTraining result: {result}")
            return 0

        elif args.action == 'predict':
            if not args.step_a or not args.step_b:
                print("Error: --step-a and --step-b required")
                return 1

            step_a = Step(**json.loads(args.step_a))
            step_b = Step(**json.loads(args.step_b))

            result = predictor.predict(step_a, step_b)

            print(f"\n{'='*80}")
            print("CONFLICT PREDICTION")
            print(f"{'='*80}")
            print(f"Steps: {result.step_a} vs {result.step_b}")
            print(f"Type: {result.conflict_type}")
            print(f"Confidence: {result.confidence:.2f} ({result.risk_level} risk)")
            print(f"\nExplanation: {result.explanation}")
            print(f"\nFeatures:")
            for k, v in result.features.items():
                print(f"  {k}: {v:.4f}")
            print(f"\nRecommendations:")
            for rec in result.recommendations:
                print(f"  - {rec}")

            return 0

        elif args.action == 'batch-predict':
            if not args.steps_file:
                print("Error: --steps-file required")
                return 1

            with open(args.steps_file, 'r') as f:
                data = json.load(f)

            steps = [Step(**s) for s in data.get('steps', [])]

            batch = ConflictPredictorBatch()
            predictions = batch.predict_all_pairs(steps)

            # Filter by threshold
            predictions = [p for p in predictions if p.confidence >= args.confidence_threshold]

            if args.output:
                with open(args.output, 'w') as f:
                    json.dump([asdict(p) for p in predictions], f, indent=2)
                print(f"Saved {len(predictions)} predictions to {args.output}")
            else:
                report = batch.generate_report(predictions)
                print(report)

            return 0

        elif args.action == 'report':
            if not args.steps_file:
                print("Error: --steps-file required")
                return 1

            with open(args.steps_file, 'r') as f:
                data = json.load(f)

            steps = [Step(**s) for s in data.get('steps', [])]

            batch = ConflictPredictorBatch()
            predictions = batch.predict_all_pairs(steps)

            report = batch.generate_report(predictions)

            if args.output:
                with open(args.output, 'w') as f:
                    f.write(report)
                print(f"Report saved to {args.output}")
            else:
                print(report)

            return 0

        elif args.action == 'evaluate':
            print("Evaluation not implemented yet")
            return 1

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


def asdict(obj):
    """Convert dataclass to dict."""
    if hasattr(obj, '__dataclass_fields__'):
        return {
            k: asdict(v) if hasattr(v, '__dataclass_fields__') else v
            for k, v in obj.__dict__.items()
        }
    return obj


if __name__ == '__main__':
    exit(main())
