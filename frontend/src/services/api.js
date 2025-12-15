import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

export const api = {
  async generateImage(prompt, brandName = null) {
    const response = await axios.post(`${API_BASE}/generate`, {
      prompt,
      brand_name: brandName,
      num_variants: 1
    });
    return response.data;
  },

  async generateImageSync(prompt, brandName = null) {
    const response = await axios.post(`${API_BASE}/generate/sync`, {
      prompt,
      brand_name: brandName,
      num_variants: 1
    });
    return response.data;
  },

  async checkJobStatus(jobId) {
    const response = await axios.get(`${API_BASE}/status/${jobId}`);
    return response.data;
  },

  async extractBrandDNA(brandName, images) {
    const formData = new FormData();
    formData.append('brand_name', brandName);
    
    images.forEach((image) => {
      formData.append('images', image);
    });

    const response = await axios.post(`${API_BASE}/brands/extract`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },

  async listBrands() {
    const response = await axios.get(`${API_BASE}/brands`);
    return response.data;
  },

  async getBrandProfile(brandName) {
    const response = await axios.get(`${API_BASE}/brands/${brandName}`);
    return response.data;
  }
};
