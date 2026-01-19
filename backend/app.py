from flask import Flask, jsonify, request
from flask_cors import CORS
from routes.evaluation import evaluation_bp
from routes.prompts import prompts_bp
from routes.inference import inference_bp
from routes.datasets import datasets_bp
from routes.optimization import optimization_bp

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Register blueprints
app.register_blueprint(evaluation_bp)
app.register_blueprint(prompts_bp)
app.register_blueprint(inference_bp)
app.register_blueprint(datasets_bp)
app.register_blueprint(optimization_bp)



# Error handler for 404
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

# Error handler for 500
@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
