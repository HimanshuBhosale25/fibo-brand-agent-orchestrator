export default function ImageGallery({ results }) {
  if (results.length === 0) {
    return (
      <div className="bg-gray-800 rounded-lg p-12 text-center shadow-2xl">
        <p className="text-gray-400 text-lg">No images generated yet. Start creating!</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h2 className="text-3xl font-bold text-white">Generated Images</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {results.map((result, idx) => (
          <div key={idx} className="bg-gray-800 rounded-lg overflow-hidden shadow-2xl">
            <img
              src={`http://localhost:8000/${result.image_path}`}
              alt="Generated"
              className="w-full h-64 object-cover"
            />
            <div className="p-6">
              <div className="space-y-2 text-sm">
                <p className="text-gray-300">
                  <span className="font-semibold text-purple-400">Iterations:</span> {result.iterations}
                </p>
                <p className="text-gray-300">
                  <span className="font-semibold text-purple-400">Time:</span>{' '}
                  {result.metrics?.time_metrics?.generation_time_minutes} minutes
                </p>
                <p className="text-gray-300">
                  <span className="font-semibold text-purple-400">Cost Saved:</span> $
                  {result.metrics?.cost_metrics?.cost_saved_usd?.toLocaleString()}
                </p>
                <div className="pt-2">
                  <a
                    href={`http://localhost:8000/${result.image_path}`}
                    download
                    className="text-purple-400 hover:text-purple-300 underline text-sm"
                  >
                    Download 8-bit PNG
                  </a>
                  {' | '}
                  <a
                    href={`http://localhost:8000/${result.image_path_16bit}`}
                    download
                    className="text-purple-400 hover:text-purple-300 underline text-sm"
                  >
                    Download 16-bit TIFF
                  </a>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
