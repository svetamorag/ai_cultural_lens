# Cultural Lens - AI-Powered Image Localization

Cultural Lens is a web application that adapts images to different cultural contexts using Google's Gemini AI models. It analyzes an uploaded image, extracts cultural markers, translates text (if any), and generates a new, culturally adapted version of the image while preserving the original mood and composition.

## Features

*   **Image Analysis**: Uses Gemini Vision (Vertex AI) to extract visual elements, cultural markers, mood, style, lighting, and composition.
*   **Cultural Adaptation**: Translates concepts and adapts cultural elements to a specified target culture.
*   **Image Generation**: Generates high-quality, localized images using Google's Imagen model (via Gemini API).
*   **Web Interface**: A user-friendly Flask web UI for uploading images and viewing side-by-side results.
*   **Custom Instructions**: Allows users to provide additional prompts to guide the generation process.

## Prerequisites

*   Python 3.11+
*   Google Cloud Project with Vertex AI API enabled.
*   `gcloud` CLI installed and authenticated.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd ImageLocalization
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Linux/Mac
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  **Environment Variables**:
    The application uses `config.py` for settings. You can override defaults using environment variables:
    *   `PROJECT_ID`: Your Google Cloud Project ID.
    *   `LOCATION`: Vertex AI location (default: `us-central1`).
    *   `PORT`: Web server port (default: `8080`).

    > **Important**: You must adjust `config.py` to match your environment, specifically the `PROJECT_ID` and `LOCATION` settings, or ensure these are set via environment variables.

2.  **Authentication**:
    Ensure you are authenticated with Google Cloud:
    ```bash
    gcloud auth application-default login
    ```

## Usage

1.  **Run the application locally:**
    ```bash
    python app.py
    ```

2.  **Access the Web UI:**
    Open your browser and navigate to `http://localhost:8080`.

3.  **Localize an Image:**
    *   Upload an image (JPEG/PNG).
    *   Enter a **Target Culture** (e.g., "Japanese", "Cyberpunk", "1950s American").
    *   (Optional) Add **Additional Instructions** for specific style or details.
    *   Click **Localize Image**.

## Deployment

The application includes a `Dockerfile` and a deployment script for Google Cloud Run.

1.  **Deploy using the script (Windows PowerShell):**
    ```powershell
    ./deploy.ps1
    ```

    Or manually:
    ```bash
    gcloud run deploy image-localization --source . --region us-central1 --allow-unauthenticated
    ```

## Project Structure

*   `app.py`: Main Flask application entry point.
*   `services/`: Contains business logic for Vision, Translation, and Generation.
*   `templates/`: HTML templates for the Web UI.
*   `static/`: CSS and static assets.
*   `models.py`: Pydantic data models.
*   `config.py`: Configuration settings.

## Technologies

*   **Flask**: Web framework.
*   **Google Vertex AI**: For Gemini Vision and Text models.
*   **Google GenAI SDK**: For Image Generation.
*   **Pydantic**: Data validation and modeling.
