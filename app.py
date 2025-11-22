from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from services import vision_service, translation_service, generation_service, storage_service
from config import config
import os
import traceback

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = config.MAX_FILE_SIZE_MB * 1024 * 1024

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/localize', methods=['POST'])
def localize():
    image_path = None
    filename = None
    
    # Check for new file upload
    if 'file' in request.files and request.files['file'].filename != '':
        file = request.files['file']
        image_path = storage_service.save_upload_file(file)
        filename = os.path.basename(image_path)
    # Check for existing file (regeneration)
    elif 'existing_filename' in request.form:
        filename = request.form.get('existing_filename')
        image_path = os.path.join(config.UPLOAD_DIR, filename)
        if not os.path.exists(image_path):
             return render_template('index.html', error="Original file not found for regeneration.")
    else:
        return redirect(request.url)

    target_culture = request.form.get('target_culture')
    
    if image_path:
        try:
            # 1. Save File (already done or retrieved)
            
            # 2. Analyze
            analysis = vision_service.analyze_image(image_path)
            
            # 3. Translate
            translation = translation_service.adapt_culture(analysis, target_culture)
            
            # 4. Generate
            additional_prompt = request.form.get('additional_prompt')
            generation = generation_service.generate_localized_image(analysis, translation, target_culture, image_path, additional_prompt)
            generated_filename = os.path.basename(generation.generated_image_path)
            
            return render_template(
                'result.html',
                target_culture=target_culture,
                original_filename=filename,
                generated_filename=generated_filename,
                analysis=analysis,
                translation=translation,
                additional_prompt=additional_prompt,
                generation_prompt=generation.generation_prompt_used
            )
            
        except Exception as e:
            traceback.print_exc()
            return render_template('index.html', error=f"An error occurred:\n{str(e)}")

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(config.UPLOAD_DIR, filename)

@app.route('/outputs/<filename>')
def generated_file(filename):
    return send_from_directory(config.OUTPUT_DIR, filename)

if __name__ == '__main__':
    app.run(host=config.HOST, port=config.PORT, debug=True)
