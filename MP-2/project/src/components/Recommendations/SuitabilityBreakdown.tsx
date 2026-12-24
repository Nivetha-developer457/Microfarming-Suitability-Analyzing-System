interface FactorScores {
    location: number;
    water: number;
    sunlight: number;
    soil: number;
    temperature: number;
    experience: number;
}

interface SuitabilityBreakdownProps {
    overallScore: number;
    factorScores?: FactorScores;
    compact?: boolean;
}

const WEIGHTS: Record<keyof FactorScores, number> = {
    location: 25,
    water: 20,
    sunlight: 20,
    soil: 15,
    temperature: 15,
    experience: 5,
};

const FACTOR_META: Record<keyof FactorScores, { label: string; icon: string; color: string; bg: string }> = {
    location: { label: 'Location', icon: '📍', color: 'bg-purple-500', bg: 'bg-purple-50' },
    water: { label: 'Water', icon: '💧', color: 'bg-blue-500', bg: 'bg-blue-50' },
    sunlight: { label: 'Sunlight', icon: '☀️', color: 'bg-yellow-400', bg: 'bg-yellow-50' },
    soil: { label: 'Soil', icon: '🪱', color: 'bg-amber-500', bg: 'bg-amber-50' },
    temperature: { label: 'Temp', icon: '🌡️', color: 'bg-red-400', bg: 'bg-red-50' },
    experience: { label: 'Skill', icon: '🌱', color: 'bg-green-500', bg: 'bg-green-50' },
};

function getScoreColor(score: number) {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-500';
}

function getScoreBg(score: number) {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-yellow-400';
    return 'bg-red-400';
}

function getOverallGradient(score: number) {
    if (score >= 80) return 'from-green-500 to-emerald-600';
    if (score >= 60) return 'from-yellow-400 to-orange-500';
    return 'from-red-400 to-rose-600';
}

export function SuitabilityBreakdown({ overallScore, factorScores, compact = false }: SuitabilityBreakdownProps) {
    // If no factor scores provided, compute approximate ones from overall
    const scores = factorScores ?? {
        location: overallScore,
        water: overallScore,
        sunlight: overallScore,
        soil: overallScore,
        temperature: overallScore,
        experience: overallScore,
    };

    if (compact) {
        return (
            <div className="space-y-1.5">
                {(Object.keys(scores) as Array<keyof FactorScores>).map((key) => {
                    const meta = FACTOR_META[key];
                    const score = scores[key];
                    return (
                        <div key={key} className="flex items-center gap-2">
                            <span className="text-xs w-20 text-gray-600 flex items-center gap-1">
                                {meta.icon} {meta.label}
                            </span>
                            <div className="flex-1 h-1.5 bg-gray-100 rounded-full overflow-hidden">
                                <div
                                    className={`h-full rounded-full ${getScoreBg(score)}`}
                                    style={{ width: `${score}%` }}
                                />
                            </div>
                            <span className={`text-xs font-bold w-8 text-right ${getScoreColor(score)}`}>
                                {score}%
                            </span>
                        </div>
                    );
                })}
            </div>
        );
    }

    return (
        <div className="space-y-3">
            {/* Overall Score Ring Display */}
            <div className={`flex items-center gap-4 p-4 bg-gradient-to-r ${getOverallGradient(overallScore)} rounded-2xl text-white`}>
                <div className="text-center">
                    <div className="text-4xl font-black">{overallScore}%</div>
                    <div className="text-xs font-semibold opacity-80 uppercase tracking-wider">Overall</div>
                </div>
                <div className="flex-1">
                    <div className="h-3 bg-white/30 rounded-full overflow-hidden">
                        <div
                            className="h-full bg-white rounded-full transition-all duration-1000"
                            style={{ width: `${overallScore}%` }}
                        />
                    </div>
                    <p className="text-xs mt-2 opacity-90">
                        {overallScore >= 80 ? '✅ Excellent match for your conditions' :
                            overallScore >= 60 ? '⚠️ Good match with some compromises' :
                                '❌ Poor match – consider other plants'}
                    </p>
                </div>
            </div>

            {/* Factor Breakdown */}
            <div className="space-y-2">
                {(Object.keys(scores) as Array<keyof FactorScores>).map((key) => {
                    const meta = FACTOR_META[key];
                    const score = scores[key];
                    const weight = WEIGHTS[key];

                    return (
                        <div key={key} className={`${meta.bg} rounded-xl p-3`}>
                            <div className="flex items-center justify-between mb-1.5">
                                <span className="text-xs font-bold text-gray-700 flex items-center gap-1.5">
                                    {meta.icon}
                                    {meta.label}
                                    <span className="text-gray-400 font-normal">({weight}% weight)</span>
                                </span>
                                <span className={`text-sm font-black ${getScoreColor(score)}`}>{score}%</span>
                            </div>
                            <div className="h-2 bg-white/80 rounded-full overflow-hidden">
                                <div
                                    className={`h-full rounded-full ${meta.color} transition-all duration-700`}
                                    style={{ width: `${score}%` }}
                                />
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
