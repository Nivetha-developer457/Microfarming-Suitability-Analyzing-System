import { useState, useEffect } from 'react';
import { ArrowLeft, AlertCircle, CheckCircle, Activity, Shield, Clock, Thermometer, Droplets, Sun, TrendingUp, Sprout } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../contexts/AuthContext';

interface DetailedAnalysis {
  imageUrl: string;
  healthStatus: string;
  diseaseDetected: string;
  diseaseType: string;
  confidenceScore: number;
  treatmentRecommendation: string;
  preventionTips: string;
  daysWithoutTreatment: number;
  postTreatmentCare: string;
  isGrowthPrediction?: boolean;
  predictedDays?: number;
  predictedWeeks?: number;
  remainingDaysRange?: [number, number];
  estimatedFields?: string[];
  growthLocation?: string;
  growthCondition?: string;
  growthTemperature?: number;
  growthCurrentAgeDays?: number;
  growthTotalDays?: number;
  growthSunlightHours?: number;
  plantName?: string;
  scientificName?: string;
  conditionScores?: {
    temperature_score: number;
    humidity_score: number;
    sunlight_score: number;
    overall_score: number;
  };
  careTips?: string[];
  careTier?: string;
  careConfidence?: number;
}

interface DetailedAnalysisPageProps {
  onBack?: () => void;
}

export function DetailedAnalysisPage({ onBack }: DetailedAnalysisPageProps) {
  const { user } = useAuth();
  const [analysis, setAnalysis] = useState<DetailedAnalysis | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleBack = () => {
    if (onBack) {
      onBack();
    } else {
      localStorage.setItem('returnToView', 'health');
      window.close();
    }
  };

  useEffect(() => {
    // Get the latest analysis from localStorage or sessionStorage
    const latestAnalysis = localStorage.getItem('latestAnalysis');
    if (latestAnalysis) {
      setAnalysis(JSON.parse(latestAnalysis));
    }
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Healthy':
        return 'text-green-600';
      case 'Analyzing Growth':
        return 'text-emerald-600';
      case 'Diseased':
        return 'text-red-600';
      case 'Pest Infestation':
        return 'text-orange-600';
      case 'Nutrient Deficiency':
        return 'text-yellow-600';
      default:
        return 'text-gray-600';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'Healthy':
        return <CheckCircle className="w-8 h-8 text-green-600" />;
      case 'Analyzing Growth':
        return <TrendingUp className="w-8 h-8 text-emerald-600" />;
      default:
        return <AlertCircle className="w-8 h-8 text-red-600" />;
    }
  };

  const getSeverityInfo = (days: number) => {
    if (days <= 3) return { level: 'Critical', color: 'bg-red-100 text-red-800', urgency: 'Immediate action required!' };
    if (days <= 7) return { level: 'High', color: 'bg-orange-100 text-orange-800', urgency: 'Urgent treatment needed' };
    if (days <= 14) return { level: 'Medium', color: 'bg-yellow-100 text-yellow-800', urgency: 'Treatment recommended' };
    return { level: 'Low', color: 'bg-blue-100 text-blue-800', urgency: 'Monitor and treat when possible' };
  };

  const getTheme = (status: string) => {
    const isHealthy = status === 'Healthy' || status === 'Analyzing Growth';
    if (isHealthy) {
      return {
        pageBg: 'bg-emerald-50 text-gray-800',
        headerBorder: 'border-b border-gray-100',
        headerAccent: 'bg-transparent',
        bannerBg: 'bg-transparent border-b border-gray-100',
        bannerText: 'text-emerald-700',
        bannerSubText: 'text-gray-400 font-normal',
        cardBorder: 'border border-gray-100/80 shadow-sm',
        cardImageRing: 'ring-1 ring-gray-100',
        sectionBg: 'bg-white',
        treatmentBg: 'bg-emerald-50/50 border border-emerald-100',
        saveBtnClass: 'bg-emerald-800 hover:bg-emerald-900 text-white font-medium',
        label: 'Healthy Plant',
        badgeBg: 'bg-emerald-50 border-emerald-100 text-emerald-700',
        iconBg: 'bg-emerald-50',
      };
    }
    return {
      pageBg: 'bg-[#fcfcfc] text-gray-800',
      headerBorder: 'border-b border-gray-100',
      headerAccent: 'bg-transparent',
      bannerBg: 'bg-transparent border-b border-gray-100',
      bannerText: 'text-gray-800',
      bannerSubText: 'text-gray-400 font-normal',
      cardBorder: 'border border-gray-100/80 shadow-sm',
      cardImageRing: 'ring-1 ring-gray-100',
      sectionBg: 'bg-white',
      treatmentBg: 'bg-rose-50/30 border border-rose-100/50 text-gray-700',
      saveBtnClass: 'bg-gray-900 hover:bg-black text-white font-medium',
      label: 'Attention Needed',
      badgeBg: 'bg-[#fcf8f8] border-red-50 text-red-700',
      iconBg: 'bg-[#fafafa]',
    };
  };

  const getSavedImageUrl = (imageUrl: string): string => {
    // Keep the exact uploaded image as requested.
    return imageUrl || '';
  };

  const appendLocalRecord = (optimizedImageUrl: string) => {
    if (!analysis) return;
    const localData = JSON.parse(localStorage.getItem('plant_analyses') || '[]');
    localData.push({
      id: Date.now().toString(),
      user_id: user?.id,
      image_url: optimizedImageUrl,
      health_status: analysis.healthStatus,
      disease_detected: `${analysis.diseaseDetected}${analysis.diseaseType ? ' (' + analysis.diseaseType + ')' : ''}`,
      disease_type: analysis.diseaseType,
      confidence_score: analysis.confidenceScore,
      treatment_recommendation: analysis.treatmentRecommendation,
      prevention_tips: analysis.preventionTips,
      days_without_treatment: analysis.daysWithoutTreatment,
      post_treatment_care: analysis.postTreatmentCare,
      created_at: new Date().toISOString(),
      is_growth_prediction: analysis.isGrowthPrediction,
      predicted_days: analysis.predictedDays,
      predicted_weeks: analysis.predictedWeeks,
      remaining_days_range: analysis.remainingDaysRange,
    });
    localStorage.setItem('plant_analyses', JSON.stringify(localData));
  };

  const handleSave = async () => {
    if (!user || !analysis) {
      alert('Please log in to save analysis results.');
      return;
    }

    setSaving(true);

    try {
      const optimizedImageUrl = getSavedImageUrl(analysis.imageUrl);

      await api.saveAnalysisRecord({
        imageUrl: optimizedImageUrl,
        healthStatus: analysis.healthStatus,
        diseaseDetected: analysis.diseaseDetected,
        diseaseType: analysis.diseaseType,
        confidenceScore: analysis.confidenceScore,
        treatmentRecommendation: analysis.treatmentRecommendation,
        preventionTips: analysis.preventionTips,
        daysWithoutTreatment: analysis.daysWithoutTreatment,
        postTreatmentCare: analysis.postTreatmentCare,
        isGrowthPrediction: analysis.isGrowthPrediction,
        predictedDays: analysis.predictedDays,
        predictedWeeks: analysis.predictedWeeks,
        remainingDaysRange: analysis.remainingDaysRange,
        estimatedFields: analysis.estimatedFields,
        growthLocation: analysis.growthLocation,
        growthCondition: analysis.growthCondition,
        growthTemperature: analysis.growthTemperature,
        growthCurrentAgeDays: analysis.growthCurrentAgeDays,
        growthTotalDays: analysis.growthTotalDays,
        growthSunlightHours: analysis.growthSunlightHours,
        plantName: analysis.plantName,
      });

      setSaved(true);
      alert('✅ Analysis saved to your profile successfully!');
    } catch (error) {
      console.error('Save failed:', error);
      appendLocalRecord(getSavedImageUrl(analysis.imageUrl));
      setSaved(true);
      alert('Saved locally (database save failed).');
    } finally {
      setSaving(false);
    }
  };

  const getDetailedCareInstructions = () => {
    if (!analysis) return [];

    if (analysis.isGrowthPrediction) {
      return [
        {
          icon: <Sun className="w-5 h-5 text-yellow-600" />,
          title: 'Sunlight Exposure',
          description: 'Ensure consistent 6-8 hours of sunlight for optimal maturity timing.'
        },
        {
          icon: <Droplets className="w-5 h-5 text-blue-600" />,
          title: 'Watering Consistency',
          description: 'Maintain even soil moisture to avoid growth stress.'
        },
        {
          icon: <TrendingUp className="w-5 h-5 text-emerald-600" />,
          title: 'Growth Monitoring',
          description: 'Measure height weekly to track against prediction curve.'
        }
      ];
    }

    const baseInstructions = [
      {
        icon: <Droplets className="w-5 h-5 text-blue-600" />,
        title: 'Watering Schedule',
        description: 'Water at soil level early morning, avoid leaf wetting. Check soil moisture 2-3 inches deep.'
      },
      {
        icon: <Sun className="w-5 h-5 text-yellow-600" />,
        title: 'Light Requirements',
        description: 'Ensure 6-8 hours of indirect sunlight. Avoid harsh afternoon sun during treatment.'
      },
      {
        icon: <Thermometer className="w-5 h-5 text-red-600" />,
        title: 'Environmental Conditions',
        description: 'Maintain temperature 65-75°F, humidity 50-60%. Ensure good air circulation.'
      },
      {
        icon: <Activity className="w-5 h-5 text-green-600" />,
        title: 'Monitoring Protocol',
        description: 'Check plant daily for new symptoms. Take photos to track progress.'
      }
    ];

    return baseInstructions;
  };

  if (!analysis) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="text-center bg-white p-8 rounded-2xl shadow-xl max-w-sm w-full">
          <AlertCircle className="w-16 h-16 text-yellow-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-800">No Data Found</h2>
          <p className="text-gray-600 mt-2 mb-6">Please complete a plant analysis first to see your detailed report.</p>
          <button
            onClick={handleBack}
            className="w-full bg-blue-600 text-white font-bold py-3 rounded-xl hover:bg-blue-700 transition-colors shadow-lg shadow-blue-100"
          >
            Return to Plant Health
          </button>
        </div>
      </div>
    );
  }

  const severityInfo = getSeverityInfo(analysis.daysWithoutTreatment);
  const theme = getTheme(analysis.healthStatus);
  const growthDurationText = analysis.remainingDaysRange
    ? `${analysis.remainingDaysRange[0]}-${analysis.remainingDaysRange[1]} Days`
    : `${analysis.predictedDays ?? 0} Days`;
  const growthMaturityLabel = analysis.remainingDaysRange
    ? `Day ${analysis.remainingDaysRange[1]}`
    : `Day ${analysis.predictedDays ?? 0}`;
  const growthModeLabel = analysis.remainingDaysRange ? 'Estimated' : 'Exact';
  const ageDays = analysis.growthCurrentAgeDays ?? 0;
  const totalDays = analysis.growthTotalDays ?? (analysis.predictedDays ?? 1) + ageDays;
  const progressPct = Math.max(0, Math.min(100, (ageDays / Math.max(totalDays, 1)) * 100));
  const currentStage = ageDays < 8 ? 'seedling' : ageDays < 28 ? 'vegetative' : 'maturity';
  const growthWindowText = analysis.remainingDaysRange
    ? `${analysis.remainingDaysRange[0]} to ${analysis.remainingDaysRange[1]} days`
    : `${analysis.predictedDays ?? 0} days`;
  const fertilizerTip = currentStage === 'seedling'
    ? 'Use mild liquid fertilizer (NPK 10-10-10 at half strength) once per week.'
    : currentStage === 'vegetative'
      ? 'Use balanced fertilizer (NPK 19-19-19 or compost tea) every 7-10 days.'
      : 'Use low-nitrogen feed and focus on watering consistency before harvest.';

  const ScoreBar = ({ label, score, color, icon }: { label: string; score: number; color: string; icon: React.ReactNode }) => (
    <div className="bg-white p-4 rounded-2xl border border-gray-100 shadow-sm transition-all hover:shadow-md">
      <div className="flex justify-between items-center mb-2">
        <div className="flex items-center gap-2">
          <div className={`p-1.5 rounded-lg ${color.replace('bg-gradient-to-r from-', 'bg-').split(' ')[0]} bg-opacity-10`}>
            {icon}
          </div>
          <span className="text-xs font-black text-gray-500 uppercase tracking-wider">{label}</span>
        </div>
        <span className="text-xs font-black text-gray-700">{score}%</span>
      </div>
      <div className="h-2.5 bg-gray-100 rounded-full overflow-hidden border border-gray-50 shadow-inner">
        <div
          className={`h-full rounded-full transition-all duration-1000 ${color}`}
          style={{ width: `${score}%` }}
        />
      </div>
    </div>
  );

  return (
    <div className={`${theme.pageBg} min-h-screen`}>
      {/* Header - Sticky & themed */}
      <div className={`bg-white/90 backdrop-blur-md shadow-sm ${theme.headerBorder} sticky top-0 z-30`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3">
          <div className="flex items-center justify-between gap-4">
            <button
              onClick={handleBack}
              className="group flex items-center gap-2 text-gray-600 hover:text-blue-600 font-semibold transition-all"
            >
              <div className="p-2 rounded-full group-hover:bg-blue-50 transition-colors">
                <ArrowLeft className="w-5 h-5" />
              </div>
              <span className="hidden sm:inline">Back to Dashboard</span>
            </button>

            <div className="flex-1 text-center hidden md:block">
              <h1 className="text-lg font-bold text-gray-800">Plant Health Report</h1>
            </div>

            <button
              onClick={handleSave}
              disabled={saving || saved}
              className={`flex items-center gap-2 px-5 py-2 rounded-full font-bold text-white shadow-md transition-all active:scale-95 ${saved
                ? 'bg-green-500'
                : theme.saveBtnClass
                } disabled:opacity-50`}
            >
              {saving ? (
                <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
              ) : saved ? (
                <CheckCircle className="w-4 h-4" />
              ) : (
                <Activity className="w-4 h-4" />
              )}
              <span>{saving ? 'Saving...' : saved ? 'Saved' : 'Save to Records'}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Main Content - Simplified Grid */}
      <div className="max-w-5xl mx-auto px-4 py-8">
        <div className="grid md:grid-cols-12 gap-6">

          {/* Summary Card - Full Width */}
          <div className={`md:col-span-12 bg-white rounded-2xl shadow-md ${theme.cardBorder} overflow-hidden`}>
            {/* Colored banner strip */}
            <div className={`${theme.bannerBg} px-6 py-3 flex items-center justify-between`}>
              <span className={`text-xs font-black uppercase tracking-widest ${theme.bannerText}`}>{theme.label}</span>
              <span className={`text-xs font-bold ${theme.bannerSubText}`}>Plant Health Report</span>
            </div>
            <div className="p-6 flex flex-col md:flex-row gap-8 items-center">
            <div className="w-full md:w-1/3">
              {analysis.imageUrl ? (
                <img
                  src={analysis.imageUrl}
                  alt="Plant analysis"
                  className={`w-full aspect-square object-cover rounded-xl shadow-inner border border-gray-100 ${theme.cardImageRing}`}
                />
              ) : (
                <div className="w-full aspect-square bg-gray-50 rounded-xl flex flex-col items-center justify-center text-gray-400 border border-gray-100 gap-2 p-4 text-center">
                  <Activity className="w-8 h-8 opacity-20" />
                  <p className="text-xs font-medium">Image preview disabled for large reports</p>
                </div>
              )}
            </div>
            <div className="flex-1 space-y-4 w-full">
              {(analysis.plantName || analysis.scientificName) && (
                <div className="flex flex-col mb-1">
                  <h2 className="text-3xl font-black text-gray-900 leading-tight">
                    {analysis.plantName || 'Herbaceous Plant'}
                  </h2>
                  {analysis.scientificName && (
                    <p className="text-md text-emerald-600 italic font-bold">
                      {analysis.scientificName}
                    </p>
                  )}
                </div>
              )}

              <div className="flex items-center justify-between border-t border-gray-100 pt-4">
                <div className="flex flex-col">
                  <div className="flex items-center gap-2">
                    {getStatusIcon(analysis.healthStatus)}
                    <h3 className={`text-xl font-bold ${getStatusColor(analysis.healthStatus)}`}>
                      {analysis.healthStatus}
                    </h3>
                  </div>
                  {!analysis.isGrowthPrediction && analysis.diseaseDetected && analysis.diseaseDetected !== 'None' && analysis.diseaseDetected !== 'N/A' && (
                    <div className="mt-1">
                      <span className="text-2xl font-black text-gray-900 border-b-4 border-red-500/30 pb-1">
                        Detected: {analysis.diseaseDetected}
                      </span>
                    </div>
                  )}
                </div>
                {!analysis.isGrowthPrediction && (
                  <div className="bg-blue-50 px-3 py-1 rounded-full border border-blue-100 flex items-center h-fit">
                    <span className="text-sm font-bold text-blue-700">
                      {`${analysis.confidenceScore}% Confidence`}
                    </span>
                  </div>
                )}
              </div>

              <div className="bg-gray-50/50 p-4 rounded-xl border border-gray-100">
                <p className="text-sm text-gray-600 font-medium leading-relaxed">
                  {analysis.isGrowthPrediction
                    ? "✨ Visual Analysis: The AI has analyzed growth nodes, leaf density, and stem thickness to estimate maturity."
                    : "🔍 Visual Analysis: The system has scanned for discoloration, spot patterns, and structural anomalies on the foliage."}
                </p>
                <div className="mt-3 pt-3 border-t border-gray-200">
                  <p className="text-[11px] text-gray-500 font-semibold italic flex items-start gap-2">
                    <AlertCircle className="w-3 h-3 mt-0.5 flex-shrink-0" />
                    <span>
                      “The current model is running with default weights and is not fine-tuned on a plant-specific dataset. 
                      Because of this, it produces wrong predictions. Proper dataset training and validation are required to improve accuracy.”
                    </span>
                  </p>
                </div>
              </div>

              {analysis.isGrowthPrediction && (
                <div className="bg-emerald-600 text-white rounded-2xl p-6 shadow-lg shadow-emerald-100 mb-4 flex items-center justify-between">
                  <div>
                    <h4 className="text-emerald-100 text-xs font-black uppercase tracking-widest mb-1">Time to Maturity</h4>
                    <p className="text-3xl font-black">Estimated {growthDurationText}</p>
                    {analysis.estimatedFields && analysis.estimatedFields.length > 0 && (
                      <p className="text-xs mt-2 text-emerald-100">Auto-estimated: {analysis.estimatedFields.join(', ')}</p>
                    )}
                  </div>
                  <div className="bg-white/20 p-4 rounded-2xl backdrop-blur-sm">
                     <Clock className="w-8 h-8 text-white" />
                  </div>
                </div>
              )}

              {analysis.isGrowthPrediction && (
                <div className="bg-white border border-emerald-100 rounded-2xl p-5 shadow-sm mb-4">
                  <div className="flex flex-col md:flex-row gap-4 items-center">
                    <img
                      src="/lettuce.webp"
                      alt="Lettuce"
                      className="w-28 h-28 rounded-xl object-cover border border-emerald-100"
                    />
                    <div className="flex-1 w-full">
                      <h4 className="text-sm font-black text-emerald-700 uppercase tracking-widest mb-2">Lettuce Growth Snapshot</h4>
                      <div className="grid grid-cols-2 gap-2 text-sm text-gray-700">
                        <div>Location: <span className="font-semibold">{analysis.growthLocation || 'N/A'}</span></div>
                        <div>Condition: <span className="font-semibold">{analysis.growthCondition || 'N/A'}</span></div>
                        <div>Temperature: <span className="font-semibold">{analysis.growthTemperature ?? 'N/A'}°C</span></div>
                        <div>Current Age: <span className="font-semibold">{Math.round(ageDays)} days</span></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {analysis.isGrowthPrediction && (
                <div className="bg-white border-2 border-emerald-100 rounded-3xl p-8 shadow-xl shadow-emerald-50/50 relative overflow-hidden">
                  <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-100/30 rounded-full blur-3xl -mr-16 -mt-16"></div>

                  <div className="flex items-center justify-between mb-8">
                    <div>
                      <h4 className="text-sm font-black text-emerald-600 uppercase tracking-[0.2em] mb-1">Growth Journey</h4>
                      <p className="text-gray-500 text-xs font-semibold">Timeline to Maturity</p>
                    </div>
                    <div className="bg-emerald-600 text-white px-4 py-2 rounded-2xl shadow-lg shadow-emerald-200">
                      <span className="text-2xl font-black">{analysis.remainingDaysRange ? `${analysis.remainingDaysRange[0]}-${analysis.remainingDaysRange[1]}` : `${analysis.predictedDays ?? 0}`}</span>
                      <span className="text-xs font-bold ml-1 uppercase">Days Left</span>
                    </div>
                  </div>

                  {/* Visual Timeline */}
                  <div className="relative pt-10 pb-6">
                    {/* Background Line */}
                    <div className="absolute top-1/2 left-0 w-full h-1 bg-gray-100 rounded-full -translate-y-1/2"></div>
                    <div className="absolute top-1/2 left-0 h-1 bg-emerald-400 rounded-full -translate-y-1/2 transition-all duration-700" style={{ width: `${progressPct}%` }}></div>

                    {/* Milestones */}
                    <div className="relative flex justify-between">
                      {/* Seedling */}
                      <div className="flex flex-col items-center gap-2 -mt-7">
                        <div className={`w-10 h-10 rounded-full border-4 border-white shadow-md flex items-center justify-center z-10 ${currentStage === 'seedling' ? 'bg-emerald-500 ring-4 ring-emerald-50' : 'bg-emerald-100'}`}>
                          <Sprout className={`w-5 h-5 ${currentStage === 'seedling' ? 'text-white' : 'text-emerald-600'}`} />
                        </div>
                        <span className={`text-[10px] font-black uppercase ${currentStage === 'seedling' ? 'text-emerald-700' : 'text-gray-500'}`}>Seedling</span>
                        <span className="text-[10px] text-gray-400 font-bold">Day 0-7</span>
                      </div>

                      {/* Growth */}
                      <div className="flex flex-col items-center gap-2 -mt-7">
                        <div className={`w-10 h-10 rounded-full border-4 border-white shadow-lg flex items-center justify-center z-10 ${currentStage === 'vegetative' ? 'bg-emerald-500 ring-4 ring-emerald-50' : 'bg-emerald-100'}`}>
                          <Activity className={`w-5 h-5 ${currentStage === 'vegetative' ? 'text-white' : 'text-emerald-600'}`} />
                        </div>
                        <span className={`text-[10px] font-black uppercase ${currentStage === 'vegetative' ? 'text-emerald-700' : 'text-gray-500'}`}>Vegetative</span>
                        <span className="text-[10px] text-gray-400 font-bold">Week 2-4</span>
                      </div>

                      {/* Maturity */}
                      <div className={`flex flex-col items-center gap-2 -mt-7 ${currentStage === 'maturity' ? '' : 'opacity-50'}`}>
                        <div className={`w-10 h-10 rounded-full border-4 border-white shadow-md flex items-center justify-center z-10 ${currentStage === 'maturity' ? 'bg-emerald-500 ring-4 ring-emerald-50' : 'bg-gray-100'}`}>
                          <CheckCircle className={`w-5 h-5 ${currentStage === 'maturity' ? 'text-white' : 'text-gray-400'}`} />
                        </div>
                        <span className={`text-[10px] font-black uppercase ${currentStage === 'maturity' ? 'text-emerald-700' : 'text-gray-500'}`}>Maturity</span>
                        <span className="text-[10px] text-gray-400 font-bold">{growthMaturityLabel}</span>
                      </div>
                    </div>
                  </div>

                  <div className="mt-8 grid grid-cols-2 gap-4">
                    <div className="bg-emerald-50/50 p-4 rounded-2xl border border-emerald-100">
                      <p className="text-[10px] font-black text-emerald-600 uppercase mb-1">Weekly Checkin</p>
                      <p className="text-sm font-bold text-gray-800">Measure height every Saturday</p>
                    </div>
                    <div className="bg-blue-50/50 p-4 rounded-2xl border border-blue-100">
                      <p className="text-[10px] font-black text-blue-600 uppercase mb-1">Watering</p>
                      <p className="text-sm font-bold text-gray-800">Check soil moisture daily</p>
                    </div>
                  </div>
                </div>
              )}

              {analysis.daysWithoutTreatment > 0 && (
                <div className={`p-4 rounded-xl border ${severityInfo.color.split(' ')[0]} ${severityInfo.color.split(' ')[1].replace('text', 'border')}`}>
                  <div className="flex items-center gap-3">
                    <Clock className="w-5 h-5" />
                    <div>
                      <p className="font-bold">Urgency: {severityInfo.level}</p>
                      <p className="text-sm opacity-90">{severityInfo.urgency}</p>
                    </div>
                  </div>
                </div>
              )}
            </div>
            </div>{/* closes p-6 flex wrapper */}
          </div>{/* closes outer card div */}

          {/* Detailed Info - Left */}
          <div className="md:col-span-7 space-y-6">
            <div className={`bg-white rounded-2xl shadow-md ${theme.cardBorder} overflow-hidden`}>
              <div className={`px-6 py-3 ${theme.bannerBg} flex items-center gap-2`}>
                {analysis.isGrowthPrediction ? (
                  <><TrendingUp className="w-4 h-4 text-white" /><span className="text-xs font-black text-white uppercase tracking-widest">Growth Insights</span></>
                ) : (
                  <><Activity className="w-4 h-4 text-white" /><span className="text-xs font-black text-white uppercase tracking-widest">Treatment Plan</span></>
                )}
              </div>
              <div className="p-6">
              <div className="space-y-4">
                {analysis.isGrowthPrediction && analysis.conditionScores && (
                  <div className="bg-white border border-gray-100 rounded-2xl p-5 shadow-sm space-y-5">
                    <p className="text-xs font-black text-gray-400 uppercase tracking-[0.2em] mb-4">
                      Environmental Condition Scores
                    </p>
                    <div className="space-y-4">
                      <ScoreBar
                        label="Temperature"
                        score={analysis.conditionScores.temperature_score}
                        color="bg-gradient-to-r from-red-400 to-red-500"
                        icon={<Thermometer className="w-3.5 h-3.5 text-red-500" />}
                      />
                      <ScoreBar
                        label="Humidity"
                        score={analysis.conditionScores.humidity_score}
                        color="bg-gradient-to-r from-blue-400 to-blue-500"
                        icon={<Droplets className="w-3.5 h-3.5 text-blue-500" />}
                      />
                      <ScoreBar
                        label="Sunlight"
                        score={analysis.conditionScores.sunlight_score}
                        color="bg-gradient-to-r from-yellow-400 to-yellow-500"
                        icon={<Sun className="w-3.5 h-3.5 text-yellow-500" />}
                      />
                      <div className="pt-4 border-t border-gray-100 flex justify-between items-center">
                        <span className="text-sm font-bold text-gray-600">Overall Suitability</span>
                        <span className={`text-lg font-black ${analysis.conditionScores.overall_score >= 75 ? 'text-green-600' : 'text-yellow-600'}`}>
                          {analysis.conditionScores.overall_score}%
                        </span>
                      </div>
                    </div>
                  </div>
                )}

                {analysis.isGrowthPrediction && analysis.careTips && (
                  <div className="bg-white border border-gray-100 rounded-2xl overflow-hidden shadow-sm">
                    <div className="px-5 py-3 bg-gray-50 border-b border-gray-100">
                      <h4 className="text-sm font-bold text-gray-700 flex items-center gap-2">
                        <Shield className="w-4 h-4 text-emerald-600" />
                        Care Tips ({analysis.careTips.length})
                      </h4>
                    </div>
                    <div className="p-4 space-y-3">
                      {analysis.careTips.map((tip: string, i: number) => (
                        <div key={i} className="flex gap-3 text-sm text-gray-600 items-start">
                          <span className="text-emerald-500 font-bold mt-0.5">✓</span>
                          <span>{tip}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {analysis.isGrowthPrediction && (
                  <div className="bg-white border border-emerald-100 rounded-2xl p-5 shadow-sm space-y-4">
                    <h4 className="text-sm font-black text-emerald-700 uppercase tracking-widest">How to Use & Handle</h4>

                    <div className="grid md:grid-cols-2 gap-3">
                      <div className="bg-emerald-50/60 border border-emerald-100 rounded-xl p-3">
                        <p className="text-xs font-bold text-emerald-700 uppercase mb-1">How to Use This Prediction</p>
                        <p className="text-sm text-gray-700 leading-relaxed">Check growth every 3-4 days. If leaf size or color drops below expected progress, re-run prediction with updated age and weather.</p>
                      </div>
                      <div className="bg-blue-50/60 border border-blue-100 rounded-xl p-3">
                        <p className="text-xs font-bold text-blue-700 uppercase mb-1">How to Handle Crop</p>
                        <p className="text-sm text-gray-700 leading-relaxed">Handle leaves gently, avoid overhead watering at night, and keep spacing for airflow to reduce stress and disease.</p>
                      </div>
                    </div>

                    <div className="grid md:grid-cols-2 gap-3">
                      <div className="bg-white border border-gray-100 rounded-xl p-3">
                        <p className="text-xs font-bold text-gray-600 uppercase mb-1">Expected Growth Time</p>
                        <p className="text-sm text-gray-800 font-semibold">Estimated remaining: {growthWindowText}</p>
                        <p className="text-xs text-gray-500 mt-1">Current stage: {currentStage.charAt(0).toUpperCase() + currentStage.slice(1)}</p>
                      </div>
                      <div className="bg-white border border-gray-100 rounded-xl p-3">
                        <p className="text-xs font-bold text-gray-600 uppercase mb-1">Recommended Fertilizer</p>
                        <p className="text-sm text-gray-800 leading-relaxed">{fertilizerTip}</p>
                      </div>
                    </div>
                  </div>
                )}

                {!analysis.isGrowthPrediction && (
                  <div className={`${theme.treatmentBg} p-4 rounded-xl text-gray-700 leading-relaxed`}>
                    {analysis.treatmentRecommendation}
                  </div>
                )}
                {analysis.postTreatmentCare && !analysis.isGrowthPrediction && (
                  <div className="bg-purple-50/50 p-4 rounded-xl border border-purple-100 mb-6">
                    <h4 className="font-bold text-purple-900 text-sm mb-1">Post-Treatment Guide</h4>
                    <p className="text-purple-800 text-sm">{analysis.postTreatmentCare}</p>
                  </div>
                )}

                {analysis.careTier && (
                  <div className="bg-emerald-900 text-white rounded-2xl p-6 shadow-xl shadow-emerald-200/50 relative overflow-hidden">
                    <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-500/20 rounded-full blur-2xl -mr-16 -mt-16"></div>
                    <div className="relative z-10">
                      <div className="flex justify-between items-start mb-4">
                        <span className="text-[10px] font-bold text-emerald-400 uppercase tracking-[0.2em]">Decision Tree Classifier • Care Advisor</span>
                        <span className="bg-emerald-500/30 text-emerald-100 text-[10px] px-2 py-0.5 rounded-full font-bold border border-emerald-400/30">Verified Model</span>
                      </div>
                      <h4 className="text-2xl font-black mb-1">Care Recommended: {analysis.careTier}</h4>
                      <div className="flex items-center gap-4 mt-4">
                        <div className="flex-1">
                          <div className="flex justify-between text-[10px] font-bold uppercase text-emerald-300 mb-1">
                            <span>Prediction Confidence</span>
                            <span>{analysis.careConfidence}%</span>
                          </div>
                          <div className="h-1.5 bg-white/10 rounded-full overflow-hidden">
                            <div className="h-full bg-emerald-400" style={{ width: `${analysis.careConfidence}%` }}></div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
              </div>{/* closes p-6 inner */}
            </div>{/* closes treatment card */}

            <div className={`bg-white rounded-2xl shadow-md ${theme.cardBorder} overflow-hidden`}>
              <div className={`px-6 py-3 ${theme.bannerBg} flex items-center gap-2`}>
                <Shield className="w-4 h-4 text-white" />
                <span className="text-xs font-black text-white uppercase tracking-widest">Prevention Tips</span>
              </div>
              <div className="p-6">
              <p className={`text-gray-700 ${theme.treatmentBg} p-4 rounded-xl`}>
                {analysis.preventionTips}
              </p>
              </div>
            </div>
          </div>

          {/* Care & Timeline - Right */}
          <div className="md:col-span-5 space-y-6">
            <div className={`bg-white rounded-2xl shadow-md ${theme.cardBorder} overflow-hidden`}>
              <div className={`px-6 py-3 ${theme.bannerBg} flex items-center gap-2`}>
                <Droplets className="w-4 h-4 text-white" />
                <span className="text-xs font-black text-white uppercase tracking-widest">Daily Care Guide</span>
              </div>
              <div className="p-6">
              <div className="space-y-3">
                {getDetailedCareInstructions().map((item, i) => (
                  <div key={i} className={`flex gap-3 items-start p-3 hover:${theme.iconBg} rounded-xl transition-colors border border-transparent hover:border-gray-100`}>
                    <div className={`mt-0.5 p-2 rounded-lg ${theme.iconBg}`}>{item.icon}</div>
                    <div>
                      <p className="font-bold text-sm text-gray-800">{item.title}</p>
                      <p className="text-xs text-gray-500">{item.description}</p>
                    </div>
                  </div>
                ))}
              </div>
              </div>
            </div>

            <button
              onClick={handleBack}
              className={`w-full py-3 border-2 rounded-xl font-bold transition-all flex items-center justify-center gap-2 ${theme.cardBorder} text-gray-600 hover:bg-white`}
            >
              <ArrowLeft className="w-4 h-4" />
              Back to Health Tab
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}