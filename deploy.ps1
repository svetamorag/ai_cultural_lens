$ErrorActionPreference = "Stop"

$PROJECT_ID = "your-project-id"
$APP_NAME = "image-localization"
$REGION = "us-central1"

Write-Host "Starting deployment for $APP_NAME to project $PROJECT_ID in $REGION..."

# Check if gcloud is installed
if (-not (Get-Command gcloud -ErrorAction SilentlyContinue)) {
    Write-Error "Google Cloud SDK (gcloud) is not installed or not in PATH. Please install it from https://cloud.google.com/sdk/docs/install and try again."
    exit 1
}

# Set project
Write-Host "Setting project to $PROJECT_ID..."
gcloud config set project $PROJECT_ID

# Enable APIs
Write-Host "Enabling necessary APIs..."
gcloud services enable run.googleapis.com artifactregistry.googleapis.com aiplatform.googleapis.com

# Build
Write-Host "Building container image..."
gcloud builds submit --tag gcr.io/$PROJECT_ID/$APP_NAME

# Deploy
Write-Host "Deploying to Cloud Run..."
# No API Key needed, using default service account
gcloud run deploy $APP_NAME --image gcr.io/$PROJECT_ID/$APP_NAME --region $REGION --allow-unauthenticated

Write-Host "Deployment Complete!"
