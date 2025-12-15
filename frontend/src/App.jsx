import { useState } from 'react';
import GenerationForm from './components/GenerationForm';
import BrandUploader from './components/BrandUploader';
import ImageGallery from './components/ImageGallery';


function App() {
  const [activeTab, setActiveTab] = useState('brand');
  const [results, setResults] = useState([]);


  const addResult = (result) => {
    setResults([result, ...results]);
  };


  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 relative overflow-hidden">
      {/* Animated background blobs */}
      <div className="absolute top-0 left-0 w-96 h-96 bg-purple-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob"></div>
      <div className="absolute top-0 right-0 w-96 h-96 bg-pink-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob animation-delay-2000"></div>
      <div className="absolute -bottom-32 left-20 w-96 h-96 bg-indigo-500 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob animation-delay-4000"></div>
      
      <div className="relative z-10 container mx-auto px-4 py-8">
        
        <header className="text-center mb-16 mt-8">
          <div className="inline-block mb-6">
            <div className="px-4 py-2 bg-white/10 backdrop-blur-md rounded-full border border-white/20 text-sm text-purple-200 font-medium">
              Bria FIBO Hackathon 2025
            </div>
          </div>
          <h1 className="text-6xl font-bold text-white mb-4 bg-clip-text text-transparent bg-gradient-to-r from-white via-purple-200 to-pink-200">
            FIBO Brand Agent
          </h1>
          <p className="text-2xl text-gray-200 mb-2">
            Multi-Agent AI System for Brand-Consistent Generation
          </p>
          <p className="text-sm text-purple-300">
            Powered by LangGraph | Gemini Vision | Bria API
          </p>
        </header>


        <div className="mb-8 max-w-4xl mx-auto">
          <div className="bg-white/5 backdrop-blur-lg rounded-2xl p-2 border border-white/10 shadow-2xl">
            <div className="flex space-x-2">
              <button
                onClick={() => setActiveTab('brand')}
                className={`flex-1 px-6 py-4 rounded-xl font-semibold transition-all duration-200 ${
                  activeTab === 'brand'
                    ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white shadow-lg transform scale-105'
                    : 'text-gray-300 hover:bg-white/5 hover:text-white'
                }`}
              >
                <div className="text-lg">Brand DNA</div>
                <div className="text-xs opacity-75">Extract Profile</div>
              </button>
              <button
                onClick={() => setActiveTab('generate')}
                className={`flex-1 px-6 py-4 rounded-xl font-semibold transition-all duration-200 ${
                  activeTab === 'generate'
                    ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white shadow-lg transform scale-105'
                    : 'text-gray-300 hover:bg-white/5 hover:text-white'
                }`}
              >
                <div className="text-lg">Generate</div>
                <div className="text-xs opacity-75">Create Images</div>
              </button>
              <button
                onClick={() => setActiveTab('gallery')}
                className={`flex-1 px-6 py-4 rounded-xl font-semibold transition-all duration-200 relative ${
                  activeTab === 'gallery'
                    ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white shadow-lg transform scale-105'
                    : 'text-gray-300 hover:bg-white/5 hover:text-white'
                }`}
              >
                <div className="text-lg">Gallery</div>
                <div className="text-xs opacity-75">
                  {results.length} {results.length === 1 ? 'Image' : 'Images'}
                </div>
                {results.length > 0 && (
                  <span className="absolute -top-1 -right-1 w-6 h-6 bg-pink-500 rounded-full flex items-center justify-center text-xs font-bold">
                    {results.length}
                  </span>
                )}
              </button>
            </div>
          </div>
        </div>


        <div className="max-w-6xl mx-auto">
          <div style={{ display: activeTab === 'brand' ? 'block' : 'none' }}>
            <BrandUploader />
          </div>
          
          <div style={{ display: activeTab === 'generate' ? 'block' : 'none' }}>
            <GenerationForm onResult={addResult} />
          </div>
          
          <div style={{ display: activeTab === 'gallery' ? 'block' : 'none' }}>
            <ImageGallery results={results} />
          </div>
        </div>


        <footer className="mt-20 mb-8 text-center">
          <div className="inline-block px-6 py-3 bg-white/5 backdrop-blur-md rounded-full border border-white/10">
            <p className="text-gray-300 text-sm">
              Best JSON-Native Workflow | LangGraph Multi-Agent Architecture
            </p>
          </div>
        </footer>
      </div>
    </div>
  );
}


export default App;
