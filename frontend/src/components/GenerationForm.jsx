import { useState, useEffect, useRef } from 'react';
import { api } from '../services/api';
import ProgressMonitor from './ProgressMonitor';
import MetricsDashboard from './MetricsDashboard';


export default function GenerationForm({ onResult }) {
  const [prompt, setPrompt] = useState('');
  const [brands, setBrands] = useState([]);
  const [selectedBrand, setSelectedBrand] = useState('');
  const [loading, setLoading] = useState(false);
  const [jobId, setJobId] = useState(null);
  const [result, setResult] = useState(null);
  const pollIntervalRef = useRef(null);


  useEffect(() => {
    loadBrands();
    
    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
        pollIntervalRef.current = null;
      }
    };
  }, []);


  const loadBrands = async () => {
    try {
      const data = await api.listBrands();
      setBrands(data.brands);
    } catch (error) {
      console.error('Failed to load brands:', error);
    }
  };


  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);


    try {
      const response = await api.generateImage(
        prompt,
        selectedBrand || null
      );
      setJobId(response.job_id);
      pollJobStatus(response.job_id);
    } catch (error) {
      alert('Generation failed: ' + error.message);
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
          onResult(status.result);
          setLoading(false);
        } else if (status.status === 'failed') {
          clearInterval(pollIntervalRef.current);
          pollIntervalRef.current = null;
          alert('Generation failed: ' + status.error);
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
      <h2 className="text-3xl font-bold text-white mb-6">Generate Image</h2>


      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Prompt
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="A professional product photo of a luxury watch on marble surface, dramatic lighting..."
            className="w-full px-4 py-3 bg-gray-700 text-white rounded-lg border border-gray-600 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none transition"
            rows={4}
            required
          />
        </div>


        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Brand Profile
          </label>
          <select
            value={selectedBrand}
            onChange={(e) => setSelectedBrand(e.target.value)}
            className="w-full px-4 py-3 bg-gray-700 text-white rounded-lg border border-gray-600 focus:border-purple-500 outline-none"
          >
            <option value="">No Brand</option>
            {brands.map((brand) => (
              <option key={brand} value={brand}>
                {brand}
              </option>
            ))}
          </select>
        </div>


        <button
          type="submit"
          disabled={loading}
          className={`w-full py-4 px-6 rounded-lg font-semibold text-white transition-all ${
            loading
              ? 'bg-gray-600 cursor-not-allowed'
              : 'bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 transform hover:scale-105'
          }`}
        >
          {loading ? 'Generating...' : 'Generate Image'}
        </button>
      </form>


      {loading && jobId && <ProgressMonitor jobId={jobId} />}


      {result && (
        <div className="mt-8">
          <h3 className="text-2xl font-bold text-white mb-4">Result</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <img
                src={`http://localhost:8000/${result.image_path}`}
                alt="Generated"
                className="w-full rounded-lg shadow-lg"
              />
              <div className="mt-4 space-y-2 text-sm text-gray-300">
                <p>8-bit PNG: {result.image_path}</p>
                <p>16-bit TIFF: {result.image_path_16bit}</p>
                <p>Iterations: {result.iterations}</p>
              </div>
            </div>


            <MetricsDashboard metrics={result.metrics} />
          </div>


          <div className="mt-6 bg-gray-900 rounded-lg p-4">
            <h4 className="font-semibold text-white mb-2">Agent Workflow Log</h4>
            <div className="space-y-1 text-sm text-gray-400 max-h-64 overflow-y-auto">
              {result.messages?.map((msg, idx) => (
                <div key={idx} className="border-l-2 border-purple-500 pl-3">
                  {msg}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
