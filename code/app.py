from flask import session
from flask import request, redirect, url_for, flash, render_template
from werkzeug.utils import secure_filename
from flask import Flask as flask
import json
import os

app = flask(__name__)
# Set the secret key to some random bytes. Keep this really secret!
ALLOWED_EXTENSIONS = {'tfstate'}
app.secret_key = b'_5#y2L"F4Q8z\n\xec]/'

@app.route('/')
def index():
    return redirect(url_for('upload_file'))

@app.route('/error')
def log_error():
    return render_template('layout.html')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_file(file):
    filename = secure_filename(file.filename)
    print(f"file uploaded: {filename}")
    #with open(file, 'r') as f:
    file_length = file.seek(0, os.SEEK_END)
    print(f"file length: {file_length}")
    file.seek(0)
    data = json.loads(file.read())
    version = data["version"]
    terraform_version  = data["terraform_version"]
    print(f" version : {version}, terraform version : {terraform_version}")
    modules = {}
    resource_count = 0
    resource_names = []
    project_id = "N/A"
    for resource in data["resources"]:
        if "module" in resource and resource["module"] not in modules:
            modules[resource["module"]] = []
            modules[resource["module"]].append({"name": resource["name"]})
            modules[resource["module"]].append({"type": resource["type"]})
        if "module" in resource and resource["module"] in modules:
            modules[resource["module"]].append({"name": resource["name"]})
            modules[resource["module"]].append({"type": resource["type"]})
            resource_names.append(resource["type"])
            resource_count += 1
        if "module" not in resource:
            resource_count += 1
            resource_names.append(resource["type"])
        if resource["type"] == "google_project":
            for instance in resource["instances"]:
                if "project_id" in instance["attributes"]:
                    project_id = instance["attributes"]["project_id"]
    print(f"no_of_modules: {len(modules)}")
    modules_count = len(modules)
    return render_template('output.html',
                            filename=filename, 
                            version=version, 
                            terraform_version=terraform_version, 
                            modules_count=modules_count,
                            resource_count=resource_count,
                            resource_names=resource_names, 
                            file_size=file_length, 
                            project_id=project_id)


@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(url_for('log_error'))
        file = request.files['file']
        # If the user does not select a file, the browser submits an
        # empty file without a filename.
        if file.filename == '':
            flash('No selected file')
            return redirect(url_for('log_error'))
        if file and allowed_file(file.filename):
            return process_file(file)
        else:
            flash('Invalid file type. Please upload a .tfstate file.')
            return redirect(url_for('log_error'))    
    return '''
        <html>
        <Title>Analyse</Title>
        <h1>Please upload the terraform state file</h1>
        <form method="post" enctype=multipart/form-data>
            <p><input type=file lang="en" name=file>
            <p><input type=submit value=Upload>
        </form>
        </html>
    '''
if __name__ == '__main__':
    app.run(port=8000, debug=True)