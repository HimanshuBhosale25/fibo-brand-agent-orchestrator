export default function MetricsDashboard({ metrics }) {
  if (!metrics) return null;

  return (
    <div className="bg-gray-900 rounded-lg p-6">
      <h4 className="text-xl font-bold text-white mb-4">Production Metrics</h4>
      
      <div className="space-y-4">
        <div className="bg-purple-900/20 border border-purple-500 rounded-lg p-4">
          <p className="text-2xl font-bold text-purple-400">
            {metrics.summary?.headline}
          </p>
          <p className="text-lg text-gray-300 mt-2">
            {metrics.summary?.savings}
          </p>
          <p className="text-xl font-semibold text-green-400 mt-2">
            {metrics.summary?.efficiency}
          </p>
        </div>

        <div className="grid grid-cols-2 gap-4 text-sm">
          <div className="bg-gray-800 rounded p-3">
            <p className="text-gray-400">Time Saved</p>
            <p className="text-white font-semibold text-lg">
              {metrics.time_metrics?.time_saved_days} days
            </p>
          </div>
          
          <div className="bg-gray-800 rounded p-3">
            <p className="text-gray-400">Cost Saved</p>
            <p className="text-white font-semibold text-lg">
              ${metrics.cost_metrics?.cost_saved_usd?.toLocaleString()}
            </p>
          </div>
          
          <div className="bg-gray-800 rounded p-3">
            <p className="text-gray-400">Generation Speed</p>
            <p className="text-white font-semibold text-lg">
              {metrics.efficiency_metrics?.images_per_hour?.toFixed(1)} img/hr
            </p>
          </div>
          
          <div className="bg-gray-800 rounded p-3">
            <p className="text-gray-400">Brand Safety</p>
            <p className="text-white font-semibold text-lg">
              {metrics.brand_safety?.compliance_percentage}%
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
