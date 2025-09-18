// Image Utilities for JSON Format Handling
// Handles Base64 encoded images from the backend

export class ImageJSONHandler {
  /**
   * Convert JSON image data to data URI for direct use in img src
   * @param {Object} imageJSON - JSON object with Base64 image data
   * @returns {string} Data URI string
   */
  static createDataURI(imageJSON) {
    if (!imageJSON || !imageJSON.data) {
      return '';
    }
    
    const mimeType = imageJSON.metadata?.mime_type || 'image/jpeg';
    return `data:${mimeType};base64,${imageJSON.data}`;
  }

  /**
   * Get image metadata from JSON
   * @param {Object} imageJSON - JSON object with image data
   * @returns {Object} Image metadata
   */
  static getImageMetadata(imageJSON) {
    if (!imageJSON || !imageJSON.metadata) {
      return null;
    }
    
    return {
      width: imageJSON.metadata.width,
      height: imageJSON.metadata.height,
      format: imageJSON.metadata.format,
      sizeKB: Math.round(imageJSON.metadata.size_bytes / 1024),
      mimeType: imageJSON.metadata.mime_type
    };
  }

  /**
   * Convert canvas to JSON image format
   * @param {HTMLCanvasElement} canvas - Canvas element
   * @param {number} quality - JPEG quality (0-1)
   * @returns {Promise<Object>} Promise resolving to JSON image object
   */
  static async canvasToJSON(canvas, quality = 0.9) {
    return new Promise((resolve) => {
      canvas.toBlob((blob) => {
        const reader = new FileReader();
        reader.onload = () => {
          const base64 = reader.result.split(',')[1];
          resolve({
            data: base64,
            metadata: {
              width: canvas.width,
              height: canvas.height,
              format: 'jpeg',
              size_bytes: Math.round(base64.length * 0.75), // Approximate
              mime_type: 'image/jpeg'
            },
            encoding: 'base64',
            source: 'canvas_capture'
          });
        };
        reader.readAsDataURL(blob);
      }, 'image/jpeg', quality);
    });
  }

  /**
   * Check if image source should use JSON format or file path
   * @param {Object} recognition - Recognition result object
   * @returns {string} Image source (data URI or file path)
   */
  static getImageSource(recognition) {
    // Prefer JSON image data if available
    if (recognition.image_json) {
      return this.createDataURI(recognition.image_json);
    }
    
    // Fallback to file path
    if (recognition.image_path) {
      return `http://localhost:8000${recognition.image_path}`;
    }
    
    // Default placeholder
    return '/static/images/placeholder.jpg';
  }

  /**
   * Log image information for debugging
   * @param {Object} imageJSON - JSON image object
   * @param {string} label - Label for logging
   */
  static logImageInfo(imageJSON, label = 'Image') {
    if (!imageJSON) {
      console.log(`📷 ${label}: No image data`);
      return;
    }
    
    const metadata = this.getImageMetadata(imageJSON);
    if (metadata) {
      console.log(`📷 ${label} Info:`, {
        dimensions: `${metadata.width}x${metadata.height}`,
        format: metadata.format,
        size: `${metadata.sizeKB}KB`,
        base64Length: imageJSON.data?.length || 0
      });
    }
  }
}

export default ImageJSONHandler;
