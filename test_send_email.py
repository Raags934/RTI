"""
Send Email Lambda Test Runner

Test the send_email Lambda function manually without Postman.

Usage: 
    python test_send_email.py send <json_data>

Examples:
    # Send a test email
    python test_send_email.py send '{"to_email":"your-email@gmail.com","subject":"Test Email","body":"This is a test email from Lambda"}'
    
    # Test validation errors
    python test_send_email.py send '{"subject":"Test","body":"Missing to_email"}'
    python test_send_email.py send '{"to_email":"invalid-email","subject":"Test","body":"Invalid email format"}'
    python test_send_email.py send '{"to_email":"test@example.com","body":"Missing subject"}'
    python test_send_email.py send '{"to_email":"test@example.com","subject":"Test"}'

Prerequisites:
    1. Configure SMTP settings in .env file:
       SMTP_HOST=smtp.gmail.com
       SMTP_PORT=587
       SMTP_USERNAME=your-email@gmail.com
       SMTP_PASSWORD=your-app-password
       SMTP_FROM_EMAIL=your-email@gmail.com
    
    2. For Gmail users:
       - Enable 2-Factor Authentication
       - Generate an App Password: https://myaccount.google.com/apppasswords
       - Use the App Password in SMTP_PASSWORD
"""

import sys
import os
import json
sys.path.insert(0, os.path.abspath('.'))

from src.lambdas.send_email.main import lambda_handler


def print_usage():
    """Print usage instructions"""
    print(__doc__)


def run_test(operation, data=None):
    """Execute the test"""
    
    if operation != "send":
        print(f"❌ Error: Unknown operation '{operation}'")
        print_usage()
        return
    
    if not data:
        print("❌ Error: JSON data required for send operation")
        print('Usage: python test_send_email.py send \'{"to_email":"test@example.com","subject":"Test","body":"Hello"}\'')
        return
    
    # Build event
    event = {
        "httpMethod": "POST",
        "path": "/send-email",
        "headers": {"Content-Type": "application/json"},
        "queryStringParameters": None,
        "pathParameters": None,
        "requestContext": {"requestId": "test-123", "stage": "dev"},
        "body": data,
        "isBase64Encoded": False
    }
    
    # Execute lambda
    print("=" * 70)
    print("🧪 Testing: SEND EMAIL")
    print("=" * 70)
    print(f"📤 Event: {json.dumps(event, indent=2)}")
    print("-" * 70)
    
    try:
        response = lambda_handler(event, None)
        print(f"📥 Response:")
        print(json.dumps(response, indent=2))
        
        # Pretty print the body if it exists
        if "body" in response:
            body = json.loads(response["body"])
            print("\n" + "=" * 70)
            print("📋 Response Body:")
            print("=" * 70)
            print(json.dumps(body, indent=2))
            
            # Check if email was sent successfully
            if response.get("statusCode") == 200:
                print("\n✅ Email sent successfully!")
                print("📧 Check your inbox to verify the email was received.")
            else:
                print("\n❌ Email sending failed. Check the error message above.")
                
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)
    
    operation = sys.argv[1]  # send
    data = sys.argv[2] if len(sys.argv) > 2 else None
    
    run_test(operation, data)
