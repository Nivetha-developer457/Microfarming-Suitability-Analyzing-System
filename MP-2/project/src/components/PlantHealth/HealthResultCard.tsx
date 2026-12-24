import { Activity } from 'lucide-react';

interface HealthResultCardProps {
  imageUrl: string;
  healthStatus: string;
  diseaseDetected: string;
  diseaseType: string;
  accuracy: number;
  treatmentRecommendation: string;
  preventionTips: string;
  daysWithoutTreatment: number;
  postTreatmentCare: string;
  isGrowthPrediction?: boolean;
  predictedDays?: number;
  predictedWeeks?: number;
  onViewDetails?: () => void;
}

export function HealthResultCard({
  imageUrl,
  healthStatus,
  diseaseDetected,
  diseaseType,
  accuracy,
  treatmentRecommendation,
  preventionTips,
  daysWithoutTreatment,
  postTreatmentCare,
  isGrowthPrediction,
  predictedDays,
  predictedWeeks,
  onViewDetails,
}: HealthResultCardProps) {


  return (
    <div className="bg-white rounded-2xl border border-gray-100/60 shadow-sm p-6 transition-all">
      {/* Header */}
      <div className="flex items-center gap-3 mb-6 pb-4 border-b border-gray-50">
        <Activity className="w-5 h-5 text-emerald-600" />
        <h2 className="text-lg font-semibold tracking-wide text-gray-800">Analysis Results</h2>
      </div>

      {/* Results */}
      <div className="space-y-5 mb-8">
        <div className="flex justify-between items-center bg-gray-50/50 p-3 rounded-xl">
          <span className="text-sm text-gray-500">Status</span>
          <span className={`font-semibold px-3 py-1 rounded-full text-xs ${healthStatus === 'Healthy' ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'}`}>
            {healthStatus}
          </span>
        </div>

        <div className="flex justify-between items-center bg-gray-50/50 p-3 rounded-xl border border-transparent">
          <span className="text-sm text-gray-500">Disease Type</span>
          <span className="text-sm text-gray-800 font-medium text-right max-w-[60%]">
            {isGrowthPrediction ? "Growth Estimation" : diseaseDetected} 
            {!isGrowthPrediction && <span className="text-gray-400 font-normal"> ({diseaseType})</span>}
          </span>
        </div>

        {isGrowthPrediction && (
          <div className="flex justify-between items-center bg-emerald-50/50 p-3 rounded-xl border border-emerald-100/50">
            <span className="text-sm text-emerald-700 font-medium">Estimated Time</span>
            <span className="text-sm text-emerald-800 font-black">{predictedDays} Days</span>
          </div>
        )}

        <div className="flex justify-between items-center bg-gray-50/50 p-3 rounded-xl">
          <span className="text-sm text-gray-500">Accuracy</span>
          <span className="text-sm text-gray-800 font-semibold">{accuracy}%</span>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3">
        <button
          onClick={() => {
            if (healthStatus === 'Healthy' && !isGrowthPrediction) {
              alert("ℹ️ Your plant appears healthy!\n\nThe detailed growth and treatment tracker is designed specifically for diseased plants. Please upload an image of a leaf with spots, yellowing, or pests to check its growing activity and recovery plan.");
              return;
            }
            
            localStorage.setItem('latestAnalysis', JSON.stringify({
              imageUrl,
              healthStatus,
              isGrowthPrediction,
              predictedDays,
              predictedWeeks,
              diseaseDetected,
              diseaseType,
              accuracy,
              treatmentRecommendation,
              preventionTips,
              daysWithoutTreatment,
              postTreatmentCare,
            }));
            if (onViewDetails) {
              onViewDetails();
            }
          }}
          className="w-full bg-emerald-700 hover:bg-emerald-800 text-white font-medium py-3 px-4 rounded-xl transition-all shadow-sm"
        >
          View Detailed Analysis
        </button>
      </div>
    </div>
  );
}
