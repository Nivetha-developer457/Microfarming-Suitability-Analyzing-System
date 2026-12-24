import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { api } from '../../lib/api';
import { SpaceUpload } from '../ImageUpload/SpaceUpload';
import { PlantHealthUpload } from '../ImageUpload/PlantHealthUpload';
import { PreferencesForm, UserPreferences } from '../Preferences/PreferencesForm';
import { RecommendationCard } from '../Recommendations/RecommendationCard';
import { DetailedAnalysisPage } from '../PlantHealth/DetailedAnalysisPage';
import { calculateRecommendations, Recommendation, Plant } from '../../utils/recommendationEngine';
import { fetchWeatherData } from '../../utils/weatherUtils';
import { LogOut, Sprout, Heart, Activity, UserCircle, ArrowRight, CheckCircle, History, ChevronDown, Trash2, Brain } from 'lucide-react';

interface SpaceAnalysis {
  id?: string;
  created_at?: string;
  imageUrl: string;
  spaceType: string;
  estimatedSize: string;
  lightingCondition: string;
  location: string;
  soilType: string;
  waterType: string;
  experienceLevel: string;
  analysisNotes: string;
  svmCategoryIndex?: number;  // 0=Minimal, 1=Balcony, 2=Vertical, 3=Premium
}

interface SavedHealthAnalysis {
  id: string;
  record_id?: number;
  record_type?: 'health' | 'growth';
  health_status: string;
  disease_detected: string;
  disease_type: string;
  confidence_score: number;
  treatment_recommendation: string;
  prevention_tips: string;
  days_without_treatment: number;
  post_treatment_care: string;
  created_at: string;
  image_url: string;
  is_growth_prediction?: boolean;
  predicted_days?: number;
  predicted_weeks?: number;
  remaining_days_range?: [number, number];
}

interface HealthAnalysis {
  imageUrl: string;
  healthStatus: string;
  diseaseDetected: string;
  diseaseType: string;
  confidenceScore: number;
  treatmentRecommendation: string;
  preventionTips: string;
  daysWithoutTreatment: number;
  postTreatmentCare: string;
  plantName?: string;
  isGrowthPrediction?: boolean;
  predictedDays?: number;
  predictedWeeks?: number;
  remainingDaysRange?: [number, number];
  estimatedFields?: string[];
}

// UserPreferences is now imported from PreferencesForm

export function Dashboard() {
  const { user, profile, signOut } = useAuth();
  const [currentView, setCurrentView] = useState<'space' | 'preferences' | 'recommendations' | 'health' | 'detailed-analysis' | 'profile-space' | 'profile-health' | 'profile-growth' | 'profile-history' | 'profile-saved-plants' | 'growth' | 'ai-assistant'>('space');
  const [spaceAnalysis, setSpaceAnalysis] = useState<SpaceAnalysis | null>(null);
  const [savedSpaceAnalyses, setSavedSpaceAnalyses] = useState<SpaceAnalysis[]>([]);
  const [preferences, setPreferences] = useState<UserPreferences | null>(null);
  const [healthAnalysis, setHealthAnalysis] = useState<HealthAnalysis | null>(null);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [savedPlants, setSavedPlants] = useState<Recommendation[]>([]);
  const [savedHealthAnalyses, setSavedHealthAnalyses] = useState<SavedHealthAnalysis[]>([]);
  const [showProfileMenu, setShowProfileMenu] = useState(false);
  const [loading, setLoading] = useState(false);
  const [spaceAnalysisId, setSpaceAnalysisId] = useState<string | null>(null);
  const [backendConnected, setBackendConnected] = useState<boolean>(false);
  
  // Cache for plants to speed up recommendations
  const plantsCache = useRef<Plant[] | null>(null);
  const [blacklistedIds, setBlacklistedIds] = useState<string[]>(() => {
    try {
      const saved = localStorage.getItem('deleted_ids');
      return saved ? JSON.parse(saved) : [];
    } catch { return []; }
  });

  const plantHealthRecords = savedHealthAnalyses.filter(item => {
    if (item.is_growth_prediction) return false;
    const status = (item.health_status || '').toLowerCase();
    const diseaseName = (item.disease_detected || '').toLowerCase();
    const isHealthy = status.includes('healthy') || diseaseName.includes('healthy');
    return !isHealthy;
  });
  const historyHealthRecords = savedHealthAnalyses.filter(item => !item.is_growth_prediction);
  const growthRecords = savedHealthAnalyses.filter(item => item.is_growth_prediction);
  const hasSpaceRecords = savedSpaceAnalyses.length > 0;
  const hasPlantHealthRecords = historyHealthRecords.length > 0;
  const hasGrowthRecords = growthRecords.length > 0;
  const hasSavedPlantRecords = savedPlants.length > 0;
  const hasAnyHistory = hasSpaceRecords || hasPlantHealthRecords || hasGrowthRecords;

  // Check Backend Status
  useEffect(() => {
    const checkBackend = async () => {
      const isConnected = await api.checkHealth();
      setBackendConnected(isConnected);
    };
    checkBackend();
    const interval = setInterval(checkBackend, 30000); // Check every 30s
    return () => clearInterval(interval);
  }, []);

  // Re-filter lists whenever blacklist changes
  useEffect(() => {
    localStorage.setItem('deleted_ids', JSON.stringify(blacklistedIds));

    // Force update of displayed lists to check against new blacklist
    if (spaceAnalysis && spaceAnalysisId && blacklistedIds.includes(String(spaceAnalysisId))) {
      setSpaceAnalysis(null);
      setSpaceAnalysisId(null);
    }

    setSavedHealthAnalyses(prev => prev.filter(item => !blacklistedIds.includes(String(item.id))));
  }, [blacklistedIds]);

  // Handle URL parameters to set initial view
  useEffect(() => {
    // Clear session data on browser close / tab close
    const clearSessionData = () => {
      localStorage.removeItem('last_space_analysis');
      localStorage.removeItem('space_analysis_pending');
      localStorage.removeItem('user_preferences');
      localStorage.removeItem('latestAnalysis');
      localStorage.removeItem('returnToView');
    };
    window.addEventListener('beforeunload', clearSessionData);
    return () => window.removeEventListener('beforeunload', clearSessionData);
  }, []);

  // Handle URL parameters to set initial view
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const view = urlParams.get('view');

    // Check localStorage for return view preference
    const returnToView = localStorage.getItem('returnToView');

    if (returnToView === 'health') {
      setCurrentView('health');
      localStorage.removeItem('returnToView'); // Clear after use
    } else if (view === 'health') {
      setCurrentView('health');
    } else if (view === 'preferences') {
      setCurrentView('preferences');
    } else if (view === 'recommendations') {
      setCurrentView('recommendations');
    } else {
      setCurrentView('space');
    }
  }, []);

  // Handle return from detailed analysis window
  useEffect(() => {
    const handleWindowFocus = () => {
      const returnToView = localStorage.getItem('returnToView');
      if (returnToView === 'health') {
        setCurrentView('health');
        localStorage.removeItem('returnToView');
      }
    };

    window.addEventListener('focus', handleWindowFocus);
    return () => window.removeEventListener('focus', handleWindowFocus);
  }, []);

  useEffect(() => {
    const fetchInitialData = async () => {
      if (!user) return;
      setLoading(true);

      // Detect page reload (F5 / Ctrl+R) using PerformanceNavigationTiming.
      // sessionStorage persists across F5 in Chrome, so we use the navigation API instead.
      const navEntry = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined;
      const isPageReload = navEntry?.type === 'reload';
      if (isPageReload) {
        localStorage.removeItem('last_space_analysis');
        localStorage.removeItem('space_analysis_pending');
        localStorage.removeItem('user_preferences');
        localStorage.removeItem('latestAnalysis');
        await loadSavedPlants();
        await loadSavedHealth();
        setCurrentView('space');
        setLoading(false);
        return;
      }

      try {
        // Load saved items
        loadSavedSpace();
        await loadSavedPlants();
        await loadSavedHealth();

        // 1. Load latest space analysis (try localStorage first for speed)
        let analysisToUse: SpaceAnalysis | null = null;
        const localSpace = localStorage.getItem('last_space_analysis');
        
        if (localSpace) {
          const spaceData = JSON.parse(localSpace);
          analysisToUse = {
            imageUrl: spaceData.imageUrl,
            spaceType: spaceData.spaceType,
            estimatedSize: spaceData.estimatedSize,
            lightingCondition: spaceData.lightingCondition,
            location: spaceData.location || '',
            soilType: spaceData.soilType || '',
            waterType: spaceData.waterType || '',
            experienceLevel: spaceData.experienceLevel || '',
            analysisNotes: spaceData.analysisNotes || '',
            svmCategoryIndex: typeof spaceData.svmCategoryIndex === 'number' ? spaceData.svmCategoryIndex : -1,
          };
          setSpaceAnalysis(analysisToUse);
          setSpaceAnalysisId(spaceData.id || 'local');
        }

        // 2. Load existing preferences (try local API first)
        let prefsToUse: UserPreferences | null = null;
        try {
          const data = await api.getPreferences();
          if (data && data.location) {
            prefsToUse = data;
          } else {
            // Sync from localStorage fallback
            const localPrefs = localStorage.getItem('user_preferences');
            if (localPrefs) {
              prefsToUse = JSON.parse(localPrefs);
              api.savePreferences(prefsToUse!).catch(console.error);
            }
          }
        } catch (e) {
          console.error("Local preference fetch failed, using fallbacks:", e);
        }

        if (prefsToUse) {
          setPreferences(prefsToUse);
          // 3. Initial Recommendation Generation — works with or without space analysis
          generateRecommendations(prefsToUse, analysisToUse);
          const urlParams = new URLSearchParams(window.location.search);
          if (!urlParams.get('view') && !localStorage.getItem('returnToView')) {
            setCurrentView('recommendations');
          }
        }
      } catch (error) {
        console.error('Error fetching initial data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchInitialData();
  }, [user]); // generateRecommendations and loadSavedPlants defined below don't need deps

  const loadSavedPlants = async () => {
    if (!user) return;
    try {
      const rows = await api.getSavedPlants();
      const transformed = (rows || []).map((row: any) => ({
        id: row.id,
        plant: row.plant,
        suitabilityScore: 85,
        weatherCompatibility: 90,
        spaceCompatibility: 80,
        careCompatibility: 85,
        growthPrediction: "Progressing well",
        fertilizerSuggestion: "Organic liquid fertilizer",
        careTips: "Ensure 6+ hours of sunlight"
      }));
      setSavedPlants(transformed);
    } catch (e) {
      console.error('Error loading saved plants:', e);
    }
  };

  const loadSavedSpace = async () => {
    if (!user) {
      setSavedSpaceAnalyses([]);
      return;
    }

    try {
      const rows = await api.getSpaceAnalyses();
      if (Array.isArray(rows)) {
        setSavedSpaceAnalyses(rows);
        return;
      }
    } catch (e) {
      console.warn('Failed to load saved space history from DB:', e);

      try {
        const historyRaw = localStorage.getItem('space_analyses_history');
        const history = historyRaw ? JSON.parse(historyRaw) : [];
        if (Array.isArray(history) && history.length > 0) {
          setSavedSpaceAnalyses(history);
          return;
        }

        const lastSpaceRaw = localStorage.getItem('last_space_analysis');
        if (lastSpaceRaw) {
          const last = JSON.parse(lastSpaceRaw);
          setSavedSpaceAnalyses([last]);
          return;
        }
      } catch (fallbackError) {
        console.warn('Failed to load saved space history fallback:', fallbackError);
      }
    }

    setSavedSpaceAnalyses([]);
  };

  const loadSavedHealth = async () => {
    const normalizeSavedHealth = (item: any): SavedHealthAnalysis => {
      const growthByStatus = (item?.health_status ?? item?.healthStatus) === 'Analyzing Growth';
      const growthByLabel = String(item?.disease_detected ?? item?.diseaseDetected ?? '').toLowerCase().includes('growth');
      const isGrowth = Boolean(item?.is_growth_prediction ?? item?.isGrowthPrediction ?? growthByStatus ?? growthByLabel);

      const predictedDays = item?.predicted_days ?? item?.predictedDays;
      const predictedWeeks = item?.predicted_weeks ?? item?.predictedWeeks;
      const remainingRange = item?.remaining_days_range ?? item?.remainingDaysRange;

      return {
        id: String(item?.id ?? Date.now()),
        record_id: Number(item?.record_id ?? item?.id ?? 0),
        record_type: item?.record_type === 'growth' ? 'growth' : 'health',
        health_status: item?.health_status ?? item?.healthStatus ?? (isGrowth ? 'Analyzing Growth' : 'Unknown'),
        disease_detected: item?.disease_detected ?? item?.diseaseDetected ?? (isGrowth ? 'Growth Prediction' : 'Unknown'),
        disease_type: item?.disease_type ?? item?.diseaseType ?? (isGrowth ? 'Growth Estimation' : ''),
        confidence_score: Number(item?.confidence_score ?? item?.confidenceScore ?? 0),
        treatment_recommendation: item?.treatment_recommendation ?? item?.treatmentRecommendation ?? '',
        prevention_tips: item?.prevention_tips ?? item?.preventionTips ?? '',
        days_without_treatment: Number(item?.days_without_treatment ?? item?.daysWithoutTreatment ?? 0),
        post_treatment_care: item?.post_treatment_care ?? item?.postTreatmentCare ?? '',
        created_at: item?.created_at ?? new Date().toISOString(),
        image_url: item?.image_url ?? item?.imageUrl ?? '',
        is_growth_prediction: isGrowth,
        predicted_days: typeof predictedDays === 'number' ? predictedDays : undefined,
        predicted_weeks: typeof predictedWeeks === 'number' ? predictedWeeks : undefined,
        remaining_days_range: Array.isArray(remainingRange) && remainingRange.length === 2
          ? [Number(remainingRange[0]), Number(remainingRange[1])]
          : undefined,
      };
    };

    let dbData: any[] = [];
    if (user) {
      try {
        const data = await api.getAnalysisRecords();
        if (Array.isArray(data)) {
          dbData = data;
        }
      } catch (e) {
        console.warn('Failed to load health records from DB:', e);
      }
    }

    const localDataString = localStorage.getItem('plant_analyses');
    const localData = localDataString ? JSON.parse(localDataString) : [];

    const combined = [...dbData, ...localData]
      .map(normalizeSavedHealth)
      .filter((item) => !blacklistedIds.includes(String(item.id)));

    const uniqueById = Array.from(new Map(combined.map((item) => [String(item.id), item])).values())
      .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());

    setSavedHealthAnalyses(uniqueById);
  };

  const handleUnsave = async (plantId: string) => {
    if (!user) return;
    if (!confirm('Are you sure you want to unsave this plant?')) return;

    try {
      await api.unsavePlant(plantId);
      setSavedPlants(prev => prev.filter(p => String(p.plant.id) !== plantId));
    } catch (e) {
      console.error('Error unsaving plant:', e);
      alert('Failed to unsave plant. Please try again.');
    }
  };

  const handleDeleteHealthAnalysis = async (analysisId: string) => {
    const idAsString = String(analysisId);
    setSavedHealthAnalyses(current =>
      current.filter(item => String(item.id) !== idAsString)
    );
    setBlacklistedIds(prev => {
      const next = [...prev, idAsString];
      localStorage.setItem('deleted_ids', JSON.stringify(next));
      return next;
    });

    if (user) {
      try {
        const target = savedHealthAnalyses.find(item => String(item.id) === idAsString);
        const recordType: 'health' | 'growth' = target?.record_type || (target?.is_growth_prediction ? 'growth' : 'health');
        const numericId = target?.record_id || (String(analysisId).includes('-') ? String(analysisId).split('-').pop() || analysisId : analysisId);
        await api.deleteAnalysisRecord(recordType, numericId);
      } catch (e) {
        console.warn('Failed to delete DB health record:', e);
      }
    }
  };

  const handleResetSpaceAnalysis = async () => {
    setSpaceAnalysis(null);
    setSpaceAnalysisId(null);
    localStorage.removeItem('last_space_analysis');
    localStorage.removeItem('space_analysis_pending');
  };

  const handleSpaceAnalyzed = async (analysis: SpaceAnalysis) => {
    console.log('Space analysis received:', analysis);
    const analysisWithMeta: SpaceAnalysis = {
      ...analysis,
      id: analysis.id || Date.now().toString(),
      created_at: analysis.created_at || new Date().toISOString(),
    };

    setSpaceAnalysis(analysisWithMeta);

    // Persist to localStorage so it survives refresh for this session
    localStorage.setItem('last_space_analysis', JSON.stringify(analysisWithMeta));

    const spaceHistory = JSON.parse(localStorage.getItem('space_analyses_history') || '[]');
    spaceHistory.unshift(analysisWithMeta);
    localStorage.setItem('space_analyses_history', JSON.stringify(spaceHistory.slice(0, 50)));
    loadSavedSpace();

    // Removed auto-navigation to allow user to see result/manual button

    setLoading(true);
    try {
      if (user) {
        const savedRecord = await api.saveSpaceAnalysis({
          imageUrl: analysis.imageUrl,
          spaceType: analysis.spaceType,
          estimatedSize: analysis.estimatedSize,
          lightingCondition: analysis.lightingCondition,
          analysisNotes: analysis.analysisNotes,
        });
        if (savedRecord?.id) {
          setSpaceAnalysisId(String(savedRecord.id));
        }
        await loadSavedSpace();
      }
    } catch (error) {
      console.error('Error saving space analysis:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateRecommendations = async (prefs: UserPreferences, specificSpaceAnalysis: SpaceAnalysis | null = null) => {
    setLoading(true);

    // Use cache if available
    let allPlants = plantsCache.current;
    if (!allPlants) {
      console.log('Fetching plants for recommendations...');
      allPlants = await api.getPlants();
      plantsCache.current = allPlants;
    }
    
    const defaultSpace = { spaceType: 'General', estimatedSize: 'Medium', lightingCondition: 'Partial Sun', location: '', soilType: '', waterType: '', experienceLevel: '', analysisNotes: '', imageUrl: '', svmCategoryIndex: -1 };
    const analysisToUse = specificSpaceAnalysis || spaceAnalysis || defaultSpace;

    if (allPlants && analysisToUse) {
      // Use existing weather data from prefs if provided, otherwise fetch
      const weather = prefs.weatherData || await fetchWeatherData(prefs.location);

      // Include SVM category index so backend uses high-accuracy scoring (Path 1)
      const prefsForBackend = {
        ...prefs,
        svmSpaceCategory: (analysisToUse as SpaceAnalysis).svmCategoryIndex ?? -1,
        spaceType: analysisToUse.spaceType,
      };
      
      let backendScores: any[] = [];
      try {
        backendScores = await api.getRecommendations(prefsForBackend, allPlants);
      } catch (e) {
        console.warn('Failed to get backend scores', e);
      }

      const recs = calculateRecommendations(allPlants, prefs, analysisToUse, weather, backendScores);
      setRecommendations(recs.slice(0, 10));
    }

    setLoading(false);
  };

  const handleHealthAnalyzed = async (analysis: HealthAnalysis) => {
    setHealthAnalysis(analysis);
    // Intentionally do not auto-save here.
    // Records are saved only from DetailedAnalysisPage -> "Save to Records"
    // to avoid duplicate entries.
  };

  const handlePreferencesSaved = async (newPrefs: UserPreferences) => {
    // 1. Optimistic Update: Switch view immediately
    setPreferences(newPrefs);
    setCurrentView('recommendations');

    // 2. Generate recommendations — works with or without space analysis
    generateRecommendations(newPrefs, spaceAnalysis);
  };

  return (
    <div className="min-h-screen bg-nature-50">
      <nav className="bg-white shadow-minimal border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <Sprout className="w-8 h-8 text-nature-600 mr-2" />
              <h1 className="text-2xl font-bold text-gray-800">Plant Recommendation System</h1>
              <div className="ml-4 flex items-center gap-1.5" title={backendConnected ? "Backend Online" : "Backend Offline"}>
                <div className={`w-3 h-3 rounded-full ${backendConnected ? 'bg-nature-500 shadow-md shadow-nature-200' : 'bg-red-500 shadow-md shadow-red-200'}`}></div>
              </div>
            </div>
            <div className="flex items-center gap-6">
              <div className="relative">
                <button
                  onClick={() => {
                    if (!showProfileMenu) {
                      loadSavedSpace();
                      loadSavedHealth();
                      loadSavedPlants();
                    }
                    setShowProfileMenu(!showProfileMenu);
                  }}
                  className="flex items-center gap-3 p-1 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  <div className="flex items-center justify-center w-10 h-10 rounded-full bg-green-50 border border-green-100 overflow-hidden">
                    <UserCircle className="w-8 h-8 text-green-600" />
                  </div>
                  <div className="flex flex-col items-start">
                    <span className="text-xs text-gray-500 font-medium leading-none text-left">Welcome,</span>
                    <span className="text-sm font-bold text-gray-800 flex items-center gap-1">
                      {profile?.username || user?.email?.split('@')[0] || 'User'}
                      <ChevronDown className={`w-4 h-4 transition-transform ${showProfileMenu ? 'rotate-180' : ''}`} />
                    </span>
                  </div>
                </button>

                {showProfileMenu && (
                  <div className="absolute right-0 mt-2 w-56 bg-white rounded-xl shadow-xl border border-gray-100 py-2 z-50 animate-in fade-in zoom-in-95 duration-200">
                    <div className="px-4 py-2 text-xs font-bold text-gray-400 uppercase tracking-wider mb-1">
                      Saved Plant Preferences
                    </div>
                    <button
                      onClick={() => {
                        loadSavedPlants();
                        setCurrentView('profile-saved-plants');
                        setShowProfileMenu(false);
                      }}
                      className="w-full flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-green-50 hover:text-green-700 transition-colors"
                    >
                      <History className="w-4 h-4" />
                      Saved Plants
                    </button>
                    <button
                      onClick={() => {
                        loadSavedHealth();
                        setCurrentView('profile-health');
                        setShowProfileMenu(false);
                      }}
                      className="w-full flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-green-50 hover:text-green-700 transition-colors"
                    >
                      <Activity className="w-4 h-4" />
                      Plant Health
                    </button>
                    <button
                      onClick={() => {
                        loadSavedHealth();
                        setCurrentView('profile-growth');
                        setShowProfileMenu(false);
                      }}
                      className="w-full flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-green-50 hover:text-green-700 transition-colors"
                    >
                      <Sprout className="w-4 h-4" />
                      Growth Prediction
                    </button>
                    {hasAnyHistory && (
                      <button
                        onClick={() => {
                          loadSavedSpace();
                          loadSavedHealth();
                          setCurrentView('profile-history');
                          setShowProfileMenu(false);
                        }}
                        className="w-full flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-green-50 hover:text-green-700 transition-colors"
                      >
                        <History className="w-4 h-4" />
                        History
                      </button>
                    )}
                    {!hasAnyHistory && (
                      <div className="px-4 py-2 text-xs text-gray-400">No saved history yet</div>
                    )}
                    <div className="border-t border-gray-100 my-1"></div>
                    <button
                      onClick={() => signOut()}
                      className="w-full flex items-center gap-3 px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors"
                    >
                      <LogOut className="w-4 h-4" />
                      Logout
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {currentView !== 'detailed-analysis' && (
          <div className="mb-6 flex gap-4 flex-wrap">
            <button
              onClick={() => setCurrentView('space')}
              className={`px-4 py-2 rounded-md font-medium transition-colors ${currentView === 'space'
                ? 'bg-green-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
                }`}
            >
              Space Analysis
            </button>
            <button
              onClick={() => setCurrentView('preferences')}
              className={`px-4 py-2 rounded-md font-medium transition-colors ${currentView === 'preferences'
                ? 'bg-green-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
                }`}
            >
              Preferences
            </button>
            <button
              onClick={() => setCurrentView('recommendations')}
              className={`px-4 py-2 rounded-md font-medium transition-colors ${currentView === 'recommendations'
                ? 'bg-green-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
                }`}
            >
              Recommendations
            </button>
            <button
              onClick={() => setCurrentView('health')}
              className={`px-4 py-2 rounded-md font-medium transition-colors flex items-center gap-2 ${currentView === 'health'
                ? 'bg-green-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
                }`}
            >
              Plant Health
            </button>
            <button
              onClick={() => {
                setHealthAnalysis(null);
                setCurrentView('growth');
              }}
              className={`px-4 py-2 rounded-md font-medium transition-colors flex items-center gap-2 ${currentView === 'growth'
                ? 'bg-emerald-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
                }`}
            >
              Growth Prediction
            </button>
          </div>
        )}

        {currentView === 'space' && (
          <div className="max-w-2xl mx-auto">
            {!spaceAnalysis ? (
              <SpaceUpload
                onImageAnalyzed={handleSpaceAnalyzed}
                onImageSelect={() => setSpaceAnalysis(null)}
              />
            ) : (
              <div className="mt-6 p-8 bg-white rounded-3xl shadow-xl border border-green-100 text-center animate-in fade-in zoom-in duration-500 max-w-lg mx-auto">
                <div className="bg-green-50 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6 shadow-inner">
                  <CheckCircle className="w-10 h-10 text-green-600" />
                </div>
                <h3 className="text-2xl font-black text-gray-800 mb-3 tracking-tight">Space Verified!</h3>
                <p className="text-gray-600 mb-8 text-base leading-relaxed">
                  Your space is suitable for growing plants so now proceed to personalized recommendations.
                </p>

                <div className="mb-6 rounded-2xl overflow-hidden shadow-md border-4 border-white aspect-video relative group ring-1 ring-green-100 font-bold uppercase tracking-widest">
                  <img src={spaceAnalysis.imageUrl} alt="Verified space" className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
                  <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/60 to-transparent p-4">
                    <span className="text-white text-xs font-bold px-2 py-1 bg-green-600 rounded">Verified Growing Area</span>
                  </div>
                </div>

                {/* SVM Suitability Insight */}
                <div className="bg-emerald-900 text-white p-6 rounded-2xl mb-8 text-left relative overflow-hidden">
                  <div className="relative z-10">
                    <div className="flex justify-between items-start mb-2">
                      <span className="text-[10px] font-bold text-emerald-400 uppercase tracking-widest">AI Expert Insight • SVM Classifier</span>
                      <span className="bg-emerald-500 text-white text-[10px] px-2 py-0.5 rounded-full font-bold">Verified</span>
                    </div>
                    <h4 className="text-lg font-bold mb-1">{spaceAnalysis.location || 'Optimal Suitability'}</h4>
                    <p className="text-sm text-emerald-100/80 leading-relaxed font-medium">
                      {spaceAnalysis.analysisNotes}
                    </p>
                  </div>
                </div>

                <div className="flex flex-col gap-4">
                  <button
                    onClick={() => {
                      setCurrentView('preferences');
                      window.scrollTo(0, 0);
                    }}
                    className="bg-green-600 text-white px-8 py-4 rounded-2xl font-bold hover:bg-green-700 transition-all shadow-xl shadow-green-200 active:scale-[0.98] flex items-center justify-center gap-3 text-lg"
                  >
                    Go to Preferences
                    <ArrowRight className="w-5 h-5" />
                  </button>
                  <button
                    onClick={handleResetSpaceAnalysis}
                    className="bg-white border-2 border-green-50 text-green-700 hover:bg-red-50 hover:text-red-600 hover:border-red-100 px-8 py-3 rounded-2xl font-bold transition-all flex items-center justify-center gap-2"
                  >
                    <Trash2 className="w-4 h-4" />
                    Reset Space Analysis
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {currentView === 'preferences' && (
          <div className="max-w-2xl mx-auto">
            {spaceAnalysis ? (
              <PreferencesForm onPreferencesSaved={handlePreferencesSaved} />
            ) : (
              <div className="text-center py-12 bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
                <div className="bg-green-50 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
                  <Sprout className="w-10 h-10 text-green-600" />
                </div>
                <h2 className="text-xl font-bold text-gray-800 mb-2">Space Analysis Required</h2>
                <p className="text-gray-600 mb-8 max-w-md mx-auto">
                  Please upload a space of your balcony, rooftops or a space you want to grow your plants.
                </p>
                <button
                  onClick={() => setCurrentView('space')}
                  className="bg-green-600 text-white px-8 py-3 rounded-xl font-bold hover:bg-green-700 transition-all shadow-lg shadow-green-100 active:scale-95"
                >
                  Go to Space Analysis
                </button>
              </div>
            )}
          </div>
        )}

        {currentView === 'recommendations' && (
          <div>
            {loading ? (
              <div className="text-center py-12">
                <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-green-600 border-t-transparent"></div>
                <p className="mt-4 text-gray-700">Generating recommendations...</p>
              </div>
            ) : (!spaceAnalysis || !preferences) && !loading ? (
              <div className="max-w-2xl mx-auto text-center py-12 bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
                <div className="bg-green-50 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
                  <Heart className="w-10 h-10 text-green-600" />
                </div>
                <h2 className="text-2xl font-bold text-gray-800 mb-2">Complete Setup Required</h2>
                <p className="text-gray-600 mb-8 max-w-md mx-auto text-lg leading-relaxed">
                  Please upload your space and set your plant preferences before checking recommendations.
                </p>
                <div className="flex gap-4 justify-center flex-wrap">
                  {!spaceAnalysis && (
                    <button
                      onClick={() => setCurrentView('space')}
                      className="bg-green-600 text-white px-6 py-3 rounded-xl font-bold hover:bg-green-700 transition-all shadow-lg"
                    >
                      Upload Space
                    </button>
                  )}
                  {!preferences && (
                    <button
                      onClick={() => setCurrentView('preferences')}
                      className="bg-white text-green-600 border-2 border-green-600 px-6 py-3 rounded-xl font-bold hover:bg-green-50 transition-all"
                    >
                      Set Preferences
                    </button>
                  )}
                </div>
              </div>
            ) : recommendations.length === 0 && !loading ? (
              <div className="max-w-2xl mx-auto text-center py-12 bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
                <div className="bg-green-50 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
                  <Heart className="w-10 h-10 text-green-600" />
                </div>
                <h2 className="text-2xl font-bold text-gray-800 mb-2">No Recommendations Found</h2>
                <p className="text-gray-600 mb-8 max-w-md mx-auto text-lg leading-relaxed">
                  We couldn't generate recommendations based on your current preferences and space analysis. Try adjusting your preferences or re-analyzing your space.
                </p>
                <div className="flex gap-4 justify-center">
                  <button
                    onClick={() => setCurrentView('preferences')}
                    className="bg-green-600 text-white px-6 py-3 rounded-xl font-bold hover:bg-green-700 transition-all shadow-lg"
                  >
                    Adjust Preferences
                  </button>
                  <button
                    onClick={() => setCurrentView('space')}
                    className="bg-white text-green-600 border-2 border-green-600 px-6 py-3 rounded-xl font-bold hover:bg-green-50 transition-all"
                  >
                    Re-Analyze Space
                  </button>
                </div>
              </div>
            ) : (
              <div>
                <h2 className="text-2xl font-bold text-gray-800 mb-6">
                  Top Plant Recommendations for You
                </h2>
                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {recommendations.map((rec, index) => (
                    <RecommendationCard
                      key={index}
                      plant={rec.plant}
                      suitabilityScore={rec.suitabilityScore}
                      weatherCompatibility={rec.weatherCompatibility}
                      spaceCompatibility={rec.spaceCompatibility}
                      careCompatibility={rec.careCompatibility}
                      factorScores={rec.factorScores}
                      growthPrediction={rec.growthPrediction}
                      fertilizerSuggestion={rec.fertilizerSuggestion}
                      careTips={rec.careTips}
                      spaceAnalysisId={spaceAnalysisId || undefined}
                      isSavedInitially={savedPlants.some(sp => sp.plant?.id === rec.plant.id)}
                      onSave={() => loadSavedPlants()}
                      onUnsave={() => handleUnsave(String(rec.plant.id))}
                    />
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {currentView === 'profile-space' && (
          <div className="max-w-7xl mx-auto px-4">
            <div className="flex items-center gap-3 mb-8">
              <div className="bg-green-100 p-3 rounded-xl">
                <Heart className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-800">Your Saved Plants</h2>
                <p className="text-gray-600 text-sm">Collection of plants you have bookmarked</p>
              </div>
            </div>

            {savedPlants.length === 0 ? (
              <div className="text-center py-20 bg-white rounded-2xl shadow-sm border border-gray-100 italic text-gray-400">
                No saved plants yet.
              </div>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                {savedPlants.map((rec) => (
                  <RecommendationCard
                    key={rec.id || rec.plant?.id || 'plant'}
                    plant={rec.plant}
                    suitabilityScore={rec.suitabilityScore}
                    weatherCompatibility={rec.weatherCompatibility}
                    spaceCompatibility={rec.spaceCompatibility}
                    careCompatibility={rec.careCompatibility}
                    factorScores={rec.factorScores}
                    growthPrediction={rec.growthPrediction}
                    fertilizerSuggestion={rec.fertilizerSuggestion}
                    careTips={rec.careTips}
                    isSavedInitially={true}
                    onUnsave={() => handleUnsave(String(rec.plant?.id || ''))}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {currentView === 'profile-saved-plants' && (
          <div className="max-w-7xl mx-auto px-4">
            <div className="flex items-center gap-3 mb-8">
              <div className="bg-green-100 p-3 rounded-xl">
                <Heart className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-800">Your Saved Plants</h2>
                <p className="text-gray-600 text-sm">Collection of plants you have bookmarked</p>
              </div>
            </div>

            {savedPlants.length === 0 ? (
              <div className="text-center py-20 bg-white rounded-2xl shadow-sm border border-gray-100 italic text-gray-400">
                No saved plants yet.
              </div>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                {savedPlants.map((rec) => (
                  <RecommendationCard
                    key={rec.id || rec.plant?.id || 'plant'}
                    plant={rec.plant}
                    suitabilityScore={rec.suitabilityScore}
                    weatherCompatibility={rec.weatherCompatibility}
                    spaceCompatibility={rec.spaceCompatibility}
                    careCompatibility={rec.careCompatibility}
                    factorScores={rec.factorScores}
                    growthPrediction={rec.growthPrediction}
                    fertilizerSuggestion={rec.fertilizerSuggestion}
                    careTips={rec.careTips}
                    isSavedInitially={true}
                    onUnsave={() => handleUnsave(String(rec.plant?.id || ''))}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {currentView === 'profile-health' && (
          <div className="max-w-7xl mx-auto px-4">
            <div className="flex items-center gap-3 mb-8">
              <div className="bg-green-100 p-3 rounded-xl">
                <Activity className="w-6 h-6 text-green-600" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-800">Your Plant Health Records</h2>
                <p className="text-gray-600 text-sm">Your previously analyzed and saved plant health reports</p>
              </div>
            </div>

            <div className="flex justify-between items-center mb-4">
              <button
                onClick={() => loadSavedHealth()}
                className="flex items-center gap-2 text-sm text-green-600 hover:text-green-700 font-bold bg-green-50 px-3 py-1.5 rounded-lg transition-colors"
              >
                <Activity className="w-4 h-4" />
                Refresh Records
              </button>

              <button
                onClick={() => {
                  if (confirm('WARN: This will delete ALL saved history from your local view?')) {
                    localStorage.removeItem('plant_analyses');
                    setSavedHealthAnalyses([]);
                    setBlacklistedIds([]);
                    alert('History cleared.');
                  }
                }}
                className="text-xs text-red-400 hover:text-red-600 underline"
              >
                Clear Local History
              </button>
            </div>

            {plantHealthRecords.length === 0 ? (
              <div className="text-center py-20 bg-white rounded-2xl shadow-sm border border-gray-100 italic text-gray-400">
                No saved health reports yet.
              </div>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6 text-left">
                {plantHealthRecords.map((item) => (
                  <div key={item.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-shadow">
                    <div className="h-40 bg-gray-100 relative">
                      {item.image_url ? (
                        <img src={item.image_url} alt="Health analysis" className="w-full h-full object-cover" />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center text-gray-300">
                          <Activity className="w-12 h-12" />
                        </div>
                      )}
                      <div className="absolute top-3 right-3">
                        <span className={`px-2 py-1 rounded-md text-[10px] font-bold uppercase tracking-wider ${item.is_growth_prediction
                          ? 'bg-emerald-100 text-emerald-700'
                          : item.health_status === 'Healthy'
                            ? 'bg-green-100 text-green-700'
                            : 'bg-red-100 text-red-700'
                          }`}>
                          {item.health_status}
                        </span>
                      </div>
                    </div>
                    <div className="p-5">
                      <h3 className="font-bold text-gray-800 mb-1">{item.disease_detected}</h3>
                      {item.is_growth_prediction && (item.remaining_days_range || item.predicted_days) && (
                        <p className="text-xs text-emerald-700 mb-1 font-semibold">
                          {item.remaining_days_range
                            ? `Estimated: ${item.remaining_days_range[0]}-${item.remaining_days_range[1]} days`
                            : `Estimated: ${item.predicted_days} days`}
                        </p>
                      )}
                      <p className="text-xs text-gray-500 mb-3">{new Date(item.created_at).toLocaleDateString()}</p>
                      <div className="flex items-center gap-2 mb-4 bg-gray-50 p-2 rounded-lg">
                        <div className="text-[10px] font-bold text-gray-400 uppercase">Confidence</div>
                        <div className="h-1.5 flex-1 bg-gray-200 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-green-500 rounded-full"
                            style={{ width: `${Number.isFinite(item.confidence_score) ? item.confidence_score : 0}%` }}
                          ></div>
                        </div>
                        <div className="text-[10px] font-bold text-green-600">{Number.isFinite(item.confidence_score) ? item.confidence_score : 0}%</div>
                      </div>
                      <div className="flex gap-2">
                        <button
                          onClick={() => {
                            localStorage.setItem('latestAnalysis', JSON.stringify({
                              imageUrl: item.image_url,
                              healthStatus: item.health_status,
                              diseaseDetected: item.disease_detected,
                              diseaseType: item.disease_type,
                              confidenceScore: item.confidence_score,
                              treatmentRecommendation: item.treatment_recommendation,
                              preventionTips: item.prevention_tips,
                              daysWithoutTreatment: item.days_without_treatment,
                              postTreatmentCare: item.post_treatment_care,
                              isGrowthPrediction: item.is_growth_prediction,
                              predictedDays: item.predicted_days,
                              predictedWeeks: item.predicted_weeks,
                              remainingDaysRange: item.remaining_days_range,
                            }));
                            setCurrentView('detailed-analysis');
                          }}
                          className="flex-1 py-2 bg-gray-50 text-gray-700 rounded-lg text-sm font-bold hover:bg-gray-100 transition-colors"
                        >
                          View Full Report
                        </button>
                        <button
                          onClick={async (e) => {
                            e.preventDefault();
                            e.stopPropagation();
                            if (confirm('Delete this record?')) {
                              // 1. Add to blacklist immediately
                              const id = String(item.id);
                              const newBlacklist = [...blacklistedIds, id];
                              setBlacklistedIds(newBlacklist);
                              localStorage.setItem('deleted_ids', JSON.stringify(newBlacklist));

                              // 2. Hide from UI
                              setSavedHealthAnalyses(prev => prev.filter(p => String(p.id) !== id));

                              // 3. Fire delete
                              await handleDeleteHealthAnalysis(id);
                            }
                          }}
                          className="p-2 text-red-500 hover:text-white hover:bg-red-500 rounded-lg transition-all shadow-sm border border-red-200 z-50 cursor-pointer"
                          title="Delete this record"
                        >
                          <Trash2 className="w-5 h-5 pointer-events-none" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {currentView === 'profile-growth' && (
          <div className="max-w-7xl mx-auto px-4">
            <div className="flex items-center gap-3 mb-8">
              <div className="bg-emerald-100 p-3 rounded-xl">
                <Sprout className="w-6 h-6 text-emerald-600" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-800">Your Growth Prediction Records</h2>
                <p className="text-gray-600 text-sm">Saved lettuce growth predictions</p>
              </div>
            </div>

            {growthRecords.length === 0 ? (
              <div className="text-center py-20 bg-white rounded-2xl shadow-sm border border-gray-100 italic text-gray-400">
                No saved growth predictions yet.
              </div>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6 text-left">
                {growthRecords.map((item) => (
                  <div key={item.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-shadow">
                    <div className="h-40 bg-gray-100 relative">
                      {item.image_url ? (
                        <img src={item.image_url} alt="Growth analysis" className="w-full h-full object-cover" />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center text-gray-300">
                          <Sprout className="w-12 h-12" />
                        </div>
                      )}
                      <div className="absolute top-3 right-3">
                        <span className="px-2 py-1 rounded-md text-[10px] font-bold uppercase tracking-wider bg-emerald-100 text-emerald-700">
                          {item.health_status}
                        </span>
                      </div>
                    </div>
                    <div className="p-5">
                      <h3 className="font-bold text-gray-800 mb-1">{item.disease_detected}</h3>
                      {item.remaining_days_range && (
                        <p className="text-xs text-emerald-700 mb-1 font-semibold">
                          Estimated: {item.remaining_days_range[0]}-{item.remaining_days_range[1]} days
                        </p>
                      )}
                      <p className="text-xs text-gray-500 mb-3">{new Date(item.created_at).toLocaleDateString()}</p>
                      <button
                        onClick={() => {
                          localStorage.setItem('latestAnalysis', JSON.stringify({
                            imageUrl: item.image_url,
                            healthStatus: item.health_status,
                            diseaseDetected: item.disease_detected,
                            diseaseType: item.disease_type,
                            confidenceScore: item.confidence_score,
                            treatmentRecommendation: item.treatment_recommendation,
                            preventionTips: item.prevention_tips,
                            daysWithoutTreatment: item.days_without_treatment,
                            postTreatmentCare: item.post_treatment_care,
                            isGrowthPrediction: item.is_growth_prediction,
                            predictedDays: item.predicted_days,
                            predictedWeeks: item.predicted_weeks,
                            remainingDaysRange: item.remaining_days_range,
                          }));
                          setCurrentView('detailed-analysis');
                        }}
                        className="w-full py-2 bg-gray-50 text-gray-700 rounded-lg text-sm font-bold hover:bg-gray-100 transition-colors"
                      >
                        View Full Report
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {currentView === 'profile-history' && (
          <div className="max-w-7xl mx-auto px-4">
            <div className="flex items-center gap-3 mb-8">
              <div className="bg-blue-100 p-3 rounded-xl">
                <History className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-800">History</h2>
                <p className="text-gray-600 text-sm">All uploaded images: Space Analysis, Plant Health, and Growth Prediction</p>
              </div>
            </div>

            {!hasAnyHistory ? (
              <div className="text-center py-20 bg-white rounded-2xl shadow-sm border border-gray-100 italic text-gray-400">
                No history yet.
              </div>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6 text-left">
                {[
                  ...savedSpaceAnalyses.map((item) => ({
                    id: `space-${String(item.id || item.created_at || Math.random())}`,
                    kind: 'Space Analysis',
                    title: item.location || 'Space Analysis',
                    subtitle: `${item.spaceType || 'Space'} • ${item.estimatedSize || 'N/A'} • ${item.lightingCondition || 'N/A'}`,
                    created_at: item.created_at || new Date().toISOString(),
                    image_url: item.imageUrl || '',
                  })),
                  ...historyHealthRecords.map((item) => ({
                    id: `health-${String(item.id)}`,
                    kind: 'Plant Health',
                    title: item.disease_detected || 'Plant Health',
                    subtitle: item.health_status || 'Analyzed',
                    created_at: item.created_at,
                    image_url: item.image_url || '',
                  })),
                  ...growthRecords.map((item) => ({
                    id: `growth-${String(item.id)}`,
                    kind: 'Growth Prediction',
                    title: item.disease_detected || 'Growth Prediction',
                    subtitle: item.remaining_days_range
                      ? `Estimated ${item.remaining_days_range[0]}-${item.remaining_days_range[1]} days`
                      : (item.predicted_days ? `Estimated ${item.predicted_days} days` : 'Analyzed'),
                    created_at: item.created_at,
                    image_url: item.image_url || '',
                  })),
                ]
                  .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
                  .map((entry) => (
                    <div key={entry.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden hover:shadow-md transition-shadow">
                      <div className="h-40 bg-gray-100 relative">
                        {entry.image_url ? (
                          <img src={entry.image_url} alt={entry.kind} className="w-full h-full object-cover" />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center text-gray-300">
                            <History className="w-12 h-12" />
                          </div>
                        )}
                        <div className="absolute top-3 right-3">
                          <span className={`px-2 py-1 rounded-md text-[10px] font-bold uppercase tracking-wider ${
                            entry.kind === 'Space Analysis'
                              ? 'bg-blue-100 text-blue-700'
                              : entry.kind === 'Growth Prediction'
                                ? 'bg-emerald-100 text-emerald-700'
                                : 'bg-green-100 text-green-700'
                          }`}>
                            {entry.kind}
                          </span>
                        </div>
                      </div>
                      <div className="p-5">
                        <h3 className="font-bold text-gray-800 mb-1">{entry.title}</h3>
                        <p className="text-xs text-gray-500 mb-2">{new Date(entry.created_at).toLocaleString()}</p>
                        <p className="text-sm text-gray-600">{entry.subtitle}</p>
                      </div>
                    </div>
                  ))}
              </div>
            )}
          </div>
        )}

        {(currentView === 'health' || currentView === 'growth') && (
          <div className="max-w-2xl mx-auto">
            {!healthAnalysis ? (
              <PlantHealthUpload
                onHealthAnalyzed={handleHealthAnalyzed}
                onImageSelect={() => setHealthAnalysis(null)}
                initialMode={currentView === 'growth' ? 'growth' : 'disease'}
                hideModeToggle={true}
              />
            ) : (
              <div className={`mt-6 p-8 bg-white rounded-3xl shadow-xl border ${healthAnalysis.isGrowthPrediction ? 'border-emerald-100' : 'border-blue-100'} text-center animate-in fade-in zoom-in duration-500`}>
                <div className={`${healthAnalysis.isGrowthPrediction ? 'bg-emerald-50' : 'bg-blue-50'} w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6 shadow-inner`}>
                  {healthAnalysis.isGrowthPrediction ? (
                    <Sprout className="w-10 h-10 text-emerald-600" />
                  ) : (
                    <Activity className="w-10 h-10 text-blue-600" />
                  )}
                </div>
                <h3 className="text-2xl font-black text-gray-800 mb-3 tracking-tight">
                  {healthAnalysis.isGrowthPrediction ? 'Growth Estimation Ready!' : 'Analysis Complete!'}
                </h3>

                {healthAnalysis.isGrowthPrediction && (
                  <div className="bg-emerald-600 text-white rounded-2xl p-4 mb-6 shadow-md shadow-emerald-100">
                    <p className="text-xs font-bold uppercase tracking-widest opacity-80">Estimated Duration</p>
                    {healthAnalysis.remainingDaysRange ? (
                      <p className="text-2xl font-black">{healthAnalysis.remainingDaysRange[0]} - {healthAnalysis.remainingDaysRange[1]} Days</p>
                    ) : (
                      <p className="text-2xl font-black">{healthAnalysis.predictedDays} Days</p>
                    )}
                    {healthAnalysis.estimatedFields && healthAnalysis.estimatedFields.length > 0 && (
                      <p className="text-xs mt-2 opacity-90">Estimated from: {healthAnalysis.estimatedFields.join(', ')}</p>
                    )}
                  </div>
                )}

                {healthAnalysis.plantName && (
                  <div className="inline-flex items-center gap-2 bg-green-50 border border-green-200 rounded-xl px-4 py-2 mb-4">
                    <span className="text-xl">🌿</span>
                    <p className="text-base font-bold text-green-800">{healthAnalysis.plantName}</p>
                  </div>
                )}

                <p className="text-gray-600 mb-8 text-base leading-relaxed">
                  {healthAnalysis.isGrowthPrediction 
                    ? "We've analyzed your plant's growth status and environmental conditions to estimate its time to maturity."
                    : "Diagnostic report generated. We've identified the health status and prepared a recovery plan for your plant."}
                </p>

                <div className="mb-8 rounded-2xl overflow-hidden shadow-md border-4 border-white aspect-video relative group ring-1 ring-blue-100 max-w-sm mx-auto">
                  <img src={healthAnalysis.imageUrl} alt="Verified plant" className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
                  <div className="absolute top-4 right-4">
                    <span className={`px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest shadow-lg ${
                      healthAnalysis.isGrowthPrediction ? 'bg-emerald-500 text-white' :
                      healthAnalysis.healthStatus === 'Healthy' ? 'bg-green-500 text-white' : 'bg-red-500 text-white'
                      }`}>
                      {healthAnalysis.isGrowthPrediction ? 'Analyzing Growth' : healthAnalysis.healthStatus}
                    </span>
                  </div>
                </div>

                <div className="flex flex-col gap-4">
                  <button
                    onClick={() => {
                      setCurrentView('detailed-analysis');
                      window.scrollTo(0, 0);
                    }}
                    className={`${healthAnalysis.isGrowthPrediction ? 'bg-emerald-600 shadow-emerald-200 hover:bg-emerald-700' : 'bg-blue-600 shadow-blue-200 hover:bg-blue-700'} text-white px-8 py-4 rounded-2xl font-bold transition-all shadow-xl active:scale-[0.98] flex items-center justify-center gap-3 text-lg`}
                  >
                    {healthAnalysis.isGrowthPrediction ? 'View Growth Details' : 'View Recovery Plan'}
                    <ArrowRight className="w-5 h-5" />
                  </button>
                  <button
                    onClick={() => setHealthAnalysis(null)}
                    className="text-gray-400 text-sm hover:text-blue-600 transition-colors font-semibold py-2"
                  >
                    Scan another plant
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {currentView === 'detailed-analysis' && (
          <DetailedAnalysisPage onBack={() => {
            setCurrentView('health');
            setHealthAnalysis(null);
          }} />
        )}


        {currentView === 'ai-assistant' && (
          <div className="max-w-2xl mx-auto px-4 text-center py-20">
            <Brain className="w-16 h-16 text-gray-200 mx-auto mb-4" />
            <h2 className="text-2xl font-bold text-gray-800">AI Assistant Integrated</h2>
            <p className="text-gray-500">ML models are now operating automatically in the background of your analysis flow.</p>
          </div>
        )}
      </div>
    </div>
  );
}
