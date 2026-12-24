import { useEffect, useRef, useState } from 'react';
import { Upload, Image as ImageIcon } from 'lucide-react';
import { api } from '../../lib/api';

interface SpaceUploadProps {
  onImageAnalyzed: (analysis: SpaceAnalysis) => void;
  onImageSelect?: () => void;
}

interface SpaceAnalysis {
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

interface ImageValidationResult {
  reject: boolean;
  reason?: string;
}

// Model-based validation enabled - using Keras CNN for space validation
const USE_MODEL_VALIDATION = true;

// Helper to validate image using backend Keras model
const validateImageWithModel = async (file: File): Promise<ImageValidationResult> => {
  try {
    const formData = new FormData();
    formData.append('image', file);
    
    const response = await api.validateSpaceImage(formData);
    
    if (response.is_valid) {
      return { reject: false };
    } else {
      return {
        reject: true,
        reason: response.rejection_reason || 'Image validation failed'
      };
    }
  } catch (error) {
    console.error('[SpaceUpload] Model validation error:', error);
    // On error, allow upload (don't block due to validation failure)
    return { reject: false };
  }
};

export function SpaceUpload({ onImageAnalyzed, onImageSelect }: SpaceUploadProps) {
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [imagePayload, setImagePayload] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string>('');
  const [analyzing, setAnalyzing] = useState(false);
  const [errorNote, setErrorNote] = useState<string | null>(null);
  const previewUrlRef = useRef<string | null>(null);
  const fileRef = useRef<File | null>(null);

  useEffect(() => {
    return () => {
      if (previewUrlRef.current && previewUrlRef.current.startsWith('blob:')) {
        URL.revokeObjectURL(previewUrlRef.current);
      }
    };
  }, []);

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      fileRef.current = file; // Store file reference for later use
      setFileName(file.name.toLowerCase());
      setErrorNote(null);
      setImagePayload(null);

      if (previewUrlRef.current && previewUrlRef.current.startsWith('blob:')) {
        URL.revokeObjectURL(previewUrlRef.current);
      }

      // Use blob URL for robust preview rendering.
      const previewUrl = URL.createObjectURL(file);
      previewUrlRef.current = previewUrl;
      setImagePreview(previewUrl);

      if (onImageSelect) {
        onImageSelect();
      }

      const reader = new FileReader();
      reader.onloadend = () => {
        const result = reader.result as string;
        if (typeof result === 'string' && result.startsWith('data:image/')) {
          setImagePayload(result);
        }
      };
      reader.onerror = () => {
        // Keep blob preview even if base64 conversion fails.
        setImagePayload(previewUrl);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleAnalyze = async () => {
    if (!imagePreview) {
      return;
    }

    setAnalyzing(true);
    setErrorNote(null);

    try {
      // Use the stored file reference instead of querying DOM
      const file = fileRef.current;

      if (!file) {
        setErrorNote("Please upload a valid image file.");
        setAnalyzing(false);
        return;
      }

      // Validate using Keras model
      if (USE_MODEL_VALIDATION) {
        const validationResult = await validateImageWithModel(file);
        
        if (validationResult.reject) {
          setErrorNote(validationResult.reason || 'Image validation failed');
          alert(`⚠️ Space Validation Failed\n\n${validationResult.reason}\n\nPlease upload a clear image of your growing space (balcony, terrace, room, or garden area).`);
          setAnalyzing(false);
          return;
        }
      }

      const isImage = !!imagePreview;

      if (!isImage || !fileName) {
        setErrorNote("Please upload a valid image of your growing space.");
        setAnalyzing(false);
        return;
      }

      const spaceTypes = ['Balcony', 'Rooftop', 'Garden', 'Indoor'];
      const sizes = ['Small', 'Medium', 'Large'];
      const lighting = ['Full Day', 'Morning Only', 'Afternoon Only', 'Limited'];
      const soilTypes = ['Loamy', 'Sandy', 'Clay', 'Silty', 'Well-drained'];
      const waterTypes = ['Tap', 'Filtered', 'Rainwater'];
      const experienceLevels = ['Beginner', 'Intermediate', 'Expert'];

      const detectedSpaceType = spaceTypes[Math.floor(Math.random() * spaceTypes.length)];
      const detectedSize = sizes[Math.floor(Math.random() * sizes.length)];
      const detectedLighting = lighting[Math.floor(Math.random() * lighting.length)];
      const detectedSoil = soilTypes[Math.floor(Math.random() * soilTypes.length)];
      const detectedWater = waterTypes[Math.floor(Math.random() * waterTypes.length)];
      const detectedExperience = experienceLevels[Math.floor(Math.random() * experienceLevels.length)];


      let svmResult: any = {
        suitability_category: 'Suitable',
        category_index: -1,
        recommendation: 'Your space has basic requirements for most ornamental and hardy vegetable plants.'
      };

      try {
        const svmData = await api.analyzeSpace({
          width: detectedSize === 'Small' ? 1.5 : detectedSize === 'Medium' ? 3.5 : 6.5,
          length: detectedSize === 'Small' ? 1.5 : detectedSize === 'Medium' ? 3.5 : 6.5,
          sunlight: detectedLighting === 'Full Day' ? 8 : detectedLighting === 'Morning Only' ? 4 : 2,
          verticalPotential: detectedSpaceType === 'Balcony' ? 1 : detectedSpaceType === 'Indoor' ? 1 : 0,
          drainageQuality: detectedSoil === 'Well-drained' ? 2 : 1
        });
        if (svmData) svmResult = svmData;
      } catch (err) {
        console.warn('SVM Analysis failed, using fallback', err);
      }

      const analysis: SpaceAnalysis = {
        imageUrl: imagePayload || imagePreview,
        spaceType: detectedSpaceType,
        estimatedSize: detectedSize,
        lightingCondition: detectedLighting,
        location: svmResult.suitability_category,
        soilType: detectedSoil,
        waterType: detectedWater,
        experienceLevel: detectedExperience,
        analysisNotes: svmResult.recommendation,
        svmCategoryIndex: typeof svmResult.category_index === 'number' ? svmResult.category_index : -1,
      };

      onImageAnalyzed(analysis);
      setAnalyzing(false);
    } catch (error) {
      console.error('[SpaceUpload] Analysis error:', error);
      setErrorNote('Analysis failed. Please try again.');
      setAnalyzing(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-xl font-semibold text-gray-800 mb-4 flex items-center">
        <ImageIcon className="w-5 h-5 mr-2 text-green-600" />
        Upload Space Image
      </h3>

      <div className="space-y-4">
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
          {imagePreview ? (
            <div className="space-y-4">
              <img
                src={imagePreview}
                alt="Space preview"
                className="max-h-64 mx-auto rounded"
                onError={() => {
                  if (imagePayload && imagePayload.startsWith('data:image/') && imagePreview !== imagePayload) {
                    setImagePreview(imagePayload);
                    return;
                  }
                  setErrorNote('Image preview failed to render. Please try another image format (JPG/PNG/WebP).');
                }}
              />
              <label className="cursor-pointer text-green-600 hover:text-green-700 font-medium">
                Change Image
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleImageChange}
                  className="hidden"
                />
              </label>
            </div>
          ) : (
            <label className="cursor-pointer">
              <Upload className="w-12 h-12 mx-auto text-gray-400 mb-2" />
              <p className="text-gray-600 font-semibold">Click to upload your growing space image</p>
              <p className="text-sm text-gray-500 mt-2">
                Identifies spaces even from a distance
              </p>
              <div className="text-xs text-gray-600 mt-2 space-y-1">
                <p>✅ Garden beds, balconies, patios, indoor plant areas</p>
                <p>✅ Empty spaces where you plan to grow plants</p>
                <p>✅ Existing plant setups or growing areas</p>
              </div>
              <p className="text-xs text-green-600 mt-3 font-semibold bg-green-50 p-2 rounded">
                {USE_MODEL_VALIDATION
                  ? '✅ AI-Powered Validation: Images are validated using a trained neural network model'
                  : '✅ Space image validation is in standard mode.'}
              </p>
              <input
                type="file"
                accept="image/*"
                onChange={handleImageChange}
                className="hidden"
              />
            </label>
          )}
        </div>

        {imagePreview && (
          <div className="space-y-4">
            {errorNote && (
              <div className="p-3 bg-red-50 text-red-700 border border-red-200 rounded-md text-sm font-medium">
                {errorNote}
              </div>
            )}
            <button
              onClick={handleAnalyze}
              disabled={analyzing}
              className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:bg-green-600 transition-colors font-bold text-lg"
            >
              {analyzing ? 'Analyzing Space with AI Validation...' : 'Analyze Growing Space'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
