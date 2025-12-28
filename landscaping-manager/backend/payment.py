"""Payment processing service for Landscaping Manager."""

import json
import uuid
import random
import string
from datetime import datetime
from typing import Dict, Any, Tuple
from abc import ABC, abstractmethod


class PaymentProcessor(ABC):
    """Abstract base class for payment processors."""
    
    @abstractmethod
    def process_payment(self, customer_id: int, amount: float, 
                       payment_method: str) -> Tuple[bool, str, str]:
        """
        Process a payment.
        
        Returns:
            Tuple of (success: bool, message: str, reference_id: str)
        """
        pass
    
    @abstractmethod
    def refund_payment(self, reference_id: str) -> Tuple[bool, str]:
        """
        Refund a payment.
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        pass


class MockPaymentProcessor(PaymentProcessor):
    """Mock payment processor for testing and demo purposes."""
    
    def __init__(self):
        """Initialize the mock payment processor."""
        self.transactions = {}
    
    def process_payment(self, customer_id: int, amount: float, 
                       payment_method: str) -> Tuple[bool, str, str]:
        """
        Process a payment (simulated).
        
        Returns:
            Tuple of (success: bool, message: str, reference_id: str)
        """
        # Generate a mock reference ID
        reference_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        
        # Simulate occasional payment failures (10% failure rate)
        success = random.random() > 0.1
        
        if success:
            self.transactions[reference_id] = {
                'customer_id': customer_id,
                'amount': amount,
                'payment_method': payment_method,
                'timestamp': datetime.now().isoformat(),
                'status': 'completed'
            }
            message = f"Payment of ${amount:.2f} processed successfully. Reference: {reference_id}"
        else:
            message = "Payment processing failed. Please try again or contact support."
        
        return success, message, reference_id if success else ""
    
    def refund_payment(self, reference_id: str) -> Tuple[bool, str]:
        """
        Refund a payment (simulated).
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        if reference_id in self.transactions:
            self.transactions[reference_id]['status'] = 'refunded'
            return True, f"Refund processed for transaction {reference_id}"
        else:
            return False, f"Transaction {reference_id} not found"


class StripePaymentProcessor(PaymentProcessor):
    """Stripe payment processor implementation."""
    
    def __init__(self, api_key: str):
        """
        Initialize Stripe payment processor.
        
        Args:
            api_key: Stripe API key
        """
        self.api_key = api_key
        # In a real implementation, you would initialize the Stripe client here
        # import stripe
        # stripe.api_key = api_key
    
    def process_payment(self, customer_id: int, amount: float, 
                       payment_method: str) -> Tuple[bool, str, str]:
        """
        Process a payment via Stripe.
        
        Returns:
            Tuple of (success: bool, message: str, reference_id: str)
        """
        # In a real implementation:
        # charge = stripe.Charge.create(
        #     amount=int(amount * 100),  # Convert to cents
        #     currency='usd',
        #     source=payment_method,
        # )
        
        # For demo purposes, we'll use mock implementation
        reference_id = f"ch_{uuid.uuid4().hex[:12]}"
        success = True
        message = f"Stripe payment of ${amount:.2f} processed. Reference: {reference_id}"
        
        return success, message, reference_id
    
    def refund_payment(self, reference_id: str) -> Tuple[bool, str]:
        """
        Refund a payment via Stripe.
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        # In a real implementation:
        # refund = stripe.Refund.create(charge=reference_id)
        
        return True, f"Refund initiated for charge {reference_id}"


class PayPalPaymentProcessor(PaymentProcessor):
    """PayPal payment processor implementation."""
    
    def __init__(self, client_id: str, client_secret: str):
        """
        Initialize PayPal payment processor.
        
        Args:
            client_id: PayPal client ID
            client_secret: PayPal client secret
        """
        self.client_id = client_id
        self.client_secret = client_secret
        # In a real implementation, you would initialize the PayPal SDK here
    
    def process_payment(self, customer_id: int, amount: float, 
                       payment_method: str) -> Tuple[bool, str, str]:
        """
        Process a payment via PayPal.
        
        Returns:
            Tuple of (success: bool, message: str, reference_id: str)
        """
        # In a real implementation, you would use the PayPal SDK
        reference_id = f"PAYID-{uuid.uuid4().hex[:12].upper()}"
        success = True
        message = f"PayPal payment of ${amount:.2f} processed. Reference: {reference_id}"
        
        return success, message, reference_id
    
    def refund_payment(self, reference_id: str) -> Tuple[bool, str]:
        """
        Refund a payment via PayPal.
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        return True, f"Refund initiated for PayPal transaction {reference_id}"


class PaymentService:
    """Main payment service interface."""
    
    def __init__(self, processor: PaymentProcessor):
        """
        Initialize payment service with a processor.
        
        Args:
            processor: PaymentProcessor instance
        """
        self.processor = processor
    
    def process_payment(self, customer_id: int, transaction_id: int,
                       amount: float, payment_method: str = 'credit_card') -> Dict[str, Any]:
        """
        Process a payment.
        
        Args:
            customer_id: Customer ID
            transaction_id: Transaction ID
            amount: Payment amount
            payment_method: Payment method (default: 'credit_card')
        
        Returns:
            Dictionary with payment result
        """
        success, message, reference_id = self.processor.process_payment(
            customer_id, amount, payment_method
        )
        
        return {
            'success': success,
            'message': message,
            'reference_id': reference_id if success else None,
            'customer_id': customer_id,
            'transaction_id': transaction_id,
            'amount': amount,
            'timestamp': datetime.now().isoformat()
        }
    
    def refund_payment(self, reference_id: str) -> Dict[str, Any]:
        """
        Refund a payment.
        
        Args:
            reference_id: Payment reference ID
        
        Returns:
            Dictionary with refund result
        """
        success, message = self.processor.refund_payment(reference_id)
        
        return {
            'success': success,
            'message': message,
            'reference_id': reference_id,
            'timestamp': datetime.now().isoformat()
        }


# Initialize default payment service (using mock processor for demo)
def get_payment_service() -> PaymentService:
    """Get the payment service instance."""
    processor = MockPaymentProcessor()
    return PaymentService(processor)
