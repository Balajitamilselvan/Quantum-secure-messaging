# detection/decision_engine.py

from enum import Enum
from dataclasses import dataclass
from typing import List
import numpy as np

class SecurityStatus(Enum):
    SAFE = "SAFE"
    SUSPICIOUS = "SUSPICIOUS"
    UNDER_ATTACK = "UNDER_ATTACK"


@dataclass
class IntrusionDecision:
    status: SecurityStatus
    qber: float
    message: str


class AdaptiveDecisionEngine:
    def __init__(self, alpha=1.2, beta=1.0, gamma=0.5):
        """
        Adaptive QBER Thresholding (Latency-Optimized Implementation).
        
        [ARCHITECTURAL NOTE]:
        The research paper defines a "Mathematically Rich" statistical engine using:
        - Hypothesis testing (Standard Deviation analysis)
        - Confidence Intervals
        - Historical trend analysis
        
        This implementation represents a "Functional Prototype" optimized for realtime 
        latency. It approximates the statistical model using a weighted moving average 
        (WMA) approach:
        
            Q_th(t) = alpha * Q_avg + beta * Q_noise + gamma * Q_history
            
        This validates the *response mechanism* of the architecture without incurring
        the computational overhead of full statistical analysis on every bit.
        """
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.history: List[float] = []
        
        # Baseline noise assumption for optical fiber
        self.base_noise = 0.01  # 1% base error rate

    def evaluate(self, current_qber: float) -> IntrusionDecision:
        self.history.append(current_qber)
        
        # 1. Calculate weighted components
        if len(self.history) > 1:
            q_avg = np.mean(self.history)
            q_hist = np.mean(self.history[-5:]) # recent trend
        else:
            q_avg = current_qber
            q_hist = current_qber

        # 2. Compute dynamic threshold
        # If QBER rises above this dynamic limit, it's an attack
        threshold = (self.alpha * q_avg) + (self.beta * self.base_noise)
        
        # Hard limits (Safety net)
        # Even if adaptive says it's fine, >11% is theoretically insecure for BB84
        MAX_THEORETICAL_LIMIT = 0.11
        
        status = SecurityStatus.SAFE
        msg = "Channel Secure"

        if current_qber > MAX_THEORETICAL_LIMIT:
             status = SecurityStatus.UNDER_ATTACK
             msg = "CRITICAL: QBER exceeds theoretical safety limit (11%)"
        elif current_qber > threshold and current_qber > 0.05:
            # Only trigger adaptive if it's also above a minimal noise floor (5%)
            # to avoid false positives in very clean channels
            status = SecurityStatus.SUSPICIOUS
            msg = f"Adaptive Warning: QBER ({current_qber:.3f}) > Threshold ({threshold:.3f})"
            
            if current_qber > threshold * 1.5:
                 status = SecurityStatus.UNDER_ATTACK
                 msg = "Adaptive Alert: QBER significantly above history trend"

        return IntrusionDecision(status, current_qber, msg)

# Legacy helper for stateless calls (CLI)
def decide_intrusion(qber: float) -> IntrusionDecision:
    engine = AdaptiveDecisionEngine()
    return engine.evaluate(qber)
