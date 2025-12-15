import { useState, useEffect, useRef } from 'react';
import { api } from '../services/api';

const getCssColor = (raw) => {
  if (!raw) return '#000000';

  // If already a hex like "#3E241E"
  if (raw.startsWith('#') && raw.length >= 7) return raw;

  // Try to extract first hex inside the string
  const match = raw.match(/#([0-9a-fA-F]{6})/);
  if (match) return match[0];

  // Known name → hex
  const colorMap = {
    Black: '#000000',
    White: '#FFFFFF',
    'Dark Grey': '#4A4A4A',
    'Light Grey': '#D3D3D3',
    Gray: '#808080',
    Grey: '#808080',
    Red: '#FF0000',
    'Vibrant Blue': '#0080FF',
    'Hot Pink': '#FF69B4',
    'Electric Blue': '#00BFFF',
    'Bright Pink': '#FF1493',
    'Dark Brown': '#3E241E',
    'Medium Brown': '#6B402B',
    'Light Beige': '#F5F5F5',
    'Warm Brown': '#633A1E',
  };

  if (colorMap[raw]) return colorMap[raw];

  // Last resort: try raw as CSS color keyword
  return raw.toLowerCase().replace(/\s+/g, '');
};

export default function BrandUploader() {
  const [brandName, setBrandName] = useState('');
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [jobId, setJobId] = useState(null);
  const pollIntervalRef = useRef(null);

  useEffect(() => {
    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
        pollIntervalRef.current = null;
      }
    };
  }, []);

  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    if (selectedFiles.length < 2 || selectedFiles.length > 5) {
      alert('Please select 2-5 images');
      return;
    }
    setFiles(selectedFiles);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (files.length < 2 || files.length > 5) {
      alert('Please select 2-5 images');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await api.extractBrandDNA(brandName, files);
      setJobId(response.job_id);
      pollJobStatus(response.job_id);
    } catch (error) {
      alert('Brand extraction failed: ' + error.message);
      setLoading(false);
    }
  };

  const pollJobStatus = async (id) => {
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current);
    }

    pollIntervalRef.current = setInterval(async () => {
      try {
        const status = await api.checkJobStatus(id);

        if (status.status === 'completed') {
          clearInterval(pollIntervalRef.current);
          pollIntervalRef.current = null;
          setResult(status.result);
          setLoading(false);
        } else if (status.status === 'failed') {
          clearInterval(pollIntervalRef.current);
          pollIntervalRef.current = null;
          alert('Extraction failed: ' + status.error);
          setLoading(false);
        }
      } catch (error) {
        clearInterval(pollIntervalRef.current);
        pollIntervalRef.current = null;
        setLoading(false);
      }
    }, 2000);
  };

  return (
    <div className="bg-gray-800 rounded-lg p-8 shadow-2xl">
      <h2 className="text-3xl font-bold text-white mb-6">Brand DNA Extractor</h2>

      <p className="text-gray-300 mb-6">
        Upload 2-5 brand images to automatically extract comprehensive visual DNA including colors, lighting,
        composition, signature elements, logos, patterns, and brand personality. This creates a reusable brand
        profile for consistent generation.
      </p>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Brand Name
          </label>
          <input
            type="text"
            value={brandName}
            onChange={(e) => setBrandName(e.target.value)}
            className="w-full px-4 py-3 bg-gray-700 text-white rounded-lg border border-gray-600 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none transition"
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Brand Images (2-5 images)
          </label>
          <div className="mt-2 flex justify-center px-6 pt-5 pb-6 border-2 border-gray-600 border-dashed rounded-lg hover:border-purple-500 transition">
            <div className="space-y-1 text-center">
              <svg
                className="mx-auto h-12 w-12 text-gray-400"
                stroke="currentColor"
                fill="none"
                viewBox="0 0 48 48"
              >
                <path
                  d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                  strokeWidth={2}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <div className="flex text-sm text-gray-400">
                <label className="relative cursor-pointer rounded-md font-medium text-purple-500 hover:text-purple-400">
                  <span>Upload files</span>
                  <input
                    type="file"
                    multiple
                    accept="image/*"
                    onChange={handleFileChange}
                    className="sr-only"
                  />
                </label>
                <p className="pl-1">or drag and drop</p>
              </div>
              <p className="text-xs text-gray-500">PNG, JPG up to 10MB each</p>
            </div>
          </div>

          {files.length > 0 && (
            <div className="mt-6">
              <p className="text-sm text-gray-300 mb-4 font-medium">
                Selected {files.length} images:
              </p>
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
                {files.map((file, idx) => (
                  <div
                    key={idx}
                    className="group relative bg-gray-700 rounded-lg overflow-hidden shadow-lg hover:shadow-2xl transition-all"
                  >
                    <img
                      src={URL.createObjectURL(file)}
                      alt={file.name}
                      className="w-full h-28 object-cover group-hover:scale-105 transition-transform duration-200"
                    />
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <button
          type="submit"
          disabled={loading || files.length < 2}
          className={`w-full py-4 px-6 rounded-lg font-semibold text-white transition-all ${
            loading || files.length < 2
              ? 'bg-gray-600 cursor-not-allowed'
              : 'bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 transform hover:scale-105'
          }`}
        >
          {loading ? 'Extracting Brand DNA...' : 'Extract Brand DNA'}
        </button>
      </form>

      {loading && (
        <div className="mt-6 bg-gray-900 rounded-lg p-4">
          <div className="flex items-center space-x-3">
            <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-purple-500"></div>
            <span className="text-gray-300">Analyzing brand images with Gemini Vision...</span>
          </div>
        </div>
      )}

      {result && (
        <div className="mt-8 bg-gray-900 rounded-lg p-6">
          <h3 className="text-2xl font-bold text-white mb-4">Brand DNA Extracted</h3>

          <div className="space-y-4">
            <div>
              <h4 className="font-semibold text-purple-400">Brand Profile</h4>
              <p className="text-gray-300">{result.brand_name}</p>
              <p className="text-sm text-gray-500">{result.profile_path}</p>
            </div>

            <div>
              <h4 className="font-semibold text-purple-400 mb-2">Technical Parameters</h4>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="text-gray-400">Colors:</span>
                  <div className="flex gap-2 mt-1 flex-wrap">
                    {result.brand_dna.color_palette?.map((color, idx) => {
                      const cssColor = getCssColor(color);
                      return (
                        <div key={idx} className="flex flex-col items-center">
                          <div
                            className="w-10 h-10 rounded border-2 border-gray-600 shadow-md"
                            style={{ backgroundColor: cssColor }}
                            title={color}
                          />
                          <span className="text-xs text-gray-400 mt-1 text-center max-w-[80px] truncate">
                            {color}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>

                <div>
                  <span className="text-gray-400">Lighting:</span>
                  <p className="text-white">{result.brand_dna.lighting}</p>
                </div>
                <div>
                  <span className="text-gray-400">Camera Angle:</span>
                  <p className="text-white">{result.brand_dna.camera_angle}</p>
                </div>
                <div>
                  <span className="text-gray-400">Composition:</span>
                  <p className="text-white">{result.brand_dna.composition}</p>
                </div>
                <div>
                  <span className="text-gray-400">Field of View:</span>
                  <p className="text-white">{result.brand_dna.fov}</p>
                </div>
                <div>
                  <span className="text-gray-400">Brand Style:</span>
                  <p className="text-white">{result.brand_dna.brand_style}</p>
                </div>
              </div>
            </div>

            {result.brand_dna.signature_elements && (
              <div>
                <h4 className="font-semibold text-purple-400 mb-2">Signature Elements</h4>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  {result.brand_dna.signature_elements.logos_symbols?.length > 0 && (
                    <div>
                      <span className="text-gray-400">Logos/Symbols:</span>
                      <p className="text-white">
                        {result.brand_dna.signature_elements.logos_symbols.join(', ')}
                      </p>
                    </div>
                  )}
                  {result.brand_dna.signature_elements.patterns_textures?.length > 0 && (
                    <div>
                      <span className="text-gray-400">Patterns:</span>
                      <p className="text-white">
                        {result.brand_dna.signature_elements.patterns_textures.join(', ')}
                      </p>
                    </div>
                  )}
                  {result.brand_dna.signature_elements.unique_shapes?.length > 0 && (
                    <div>
                      <span className="text-gray-400">Unique Shapes:</span>
                      <p className="text-white">
                        {result.brand_dna.signature_elements.unique_shapes.join(', ')}
                      </p>
                    </div>
                  )}
                  {result.brand_dna.signature_elements.color_treatments?.length > 0 && (
                    <div>
                      <span className="text-gray-400">Color Treatments:</span>
                      <p className="text-white">
                        {result.brand_dna.signature_elements.color_treatments.join(', ')}
                      </p>
                    </div>
                  )}
                </div>
              </div>
            )}

            {result.brand_dna.brand_personality && (
              <div>
                <h4 className="font-semibold text-purple-400 mb-2">Brand Personality</h4>
                <p className="text-white">
                  {result.brand_dna.brand_personality.join(', ')}
                </p>
              </div>
            )}

            {result.brand_dna.visual_motifs && (
              <div>
                <h4 className="font-semibold text-purple-400 mb-2">Visual Motifs</h4>
                <p className="text-white text-sm">
                  {result.brand_dna.visual_motifs.join(', ')}
                </p>
              </div>
            )}

            <div>
              <span className="text-gray-400">Consistency Score:</span>
              <p className="text-white">
                {(result.brand_dna.consistency_score * 100).toFixed(0)}%
              </p>
            </div>

            <div className="bg-green-900/20 border border-green-500 rounded-lg p-4">
              <p className="text-green-400 font-semibold">
                Brand profile saved! You can now use "{result.brand_name}" when generating images.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
