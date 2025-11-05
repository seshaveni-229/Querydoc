"""Test the upload endpoint."""
import os
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_upload():
    # Create a small test PDF
    current_dir = Path(__file__).parent
    test_file_path = current_dir / "test.pdf"
    
    if not test_file_path.exists():
        # Create a minimal test PDF if it doesn't exist
        try:
            from reportlab.pdfgen import canvas
            c = canvas.Canvas(str(test_file_path))
            c.drawString(100, 750, "Test PDF document")
            c.save()
        except Exception as e:
            print(f"Could not create test PDF: {e}")
            return

    # Test the upload
    with open(test_file_path, "rb") as f:
        response = client.post(
            "/api/upload/",
            files={"file": ("test.pdf", f, "application/pdf")}
        )
        print(f"Upload Response: {response.status_code}")
        print(f"Response JSON: {response.json()}")

if __name__ == "__main__":
    test_upload()