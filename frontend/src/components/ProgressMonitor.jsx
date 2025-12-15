export default function ProgressMonitor({ jobId }) {
  return (
    <div className="mt-6 bg-gray-900 rounded-lg p-6">
      <h3 className="text-xl font-bold text-white mb-4">Multi-Agent Workflow Progress</h3>
      
      <div className="space-y-3">
        <div className="flex items-center space-x-3">
          <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-purple-500"></div>
          <span className="text-gray-300">Agent 1: Analyzing requirements...</span>
        </div>
        <div className="flex items-center space-x-3">
          <div className="animate-pulse rounded-full h-5 w-5 bg-purple-500/20"></div>
          <span className="text-gray-400">Agent 2: Generating FIBO JSON parameters...</span>
        </div>
        <div className="flex items-center space-x-3">
          <div className="rounded-full h-5 w-5 bg-gray-700"></div>
          <span className="text-gray-500">Agent 3: Validating brand compliance...</span>
        </div>
        <div className="flex items-center space-x-3">
          <div className="rounded-full h-5 w-5 bg-gray-700"></div>
          <span className="text-gray-500">Agent 4: Quality analysis...</span>
        </div>
        <div className="flex items-center space-x-3">
          <div className="rounded-full h-5 w-5 bg-gray-700"></div>
          <span className="text-gray-500">FIBO Generator: Creating image...</span>
        </div>
      </div>

      <p className="mt-4 text-sm text-gray-500">Job ID: {jobId}</p>
    </div>
  );
}
