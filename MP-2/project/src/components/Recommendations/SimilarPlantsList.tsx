import React, { useState, useEffect } from 'react';
import {
    Copy,
    ChevronRight,
    Info,
    Zap
} from 'lucide-react';
import { api } from '../../lib/api';
import { Plant } from '../../utils/recommendationEngine';

interface SimilarPlantsListProps {
    plant: Plant;
    allPlants: Plant[];
}

export const SimilarPlantsList: React.FC<SimilarPlantsListProps> = ({ plant, allPlants }) => {
    const [similar, setSimilar] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        const fetchSimilar = async () => {
            if (!plant || allPlants.length < 2) return;
            setLoading(true);
            try {
                const data = await api.getSimilarPlants(plant, allPlants, 3);
                setSimilar(data);
            } catch (err) {
                console.error('Error fetching similar plants:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchSimilar();
    }, [plant, allPlants]);

    if (loading) {
        return (
            <div className="flex items-center gap-2 text-slate-400 text-xs animate-pulse py-2">
                <Zap className="w-3 h-3" />
                Finding similar plants...
            </div>
        );
    }

    if (similar.length === 0) return null;

    return (
        <div className="mt-6 border-t border-slate-100 pt-4">
            <div className="flex items-center gap-2 mb-3 text-slate-500">
                <Copy className="w-3.5 h-3.5" />
                <span className="text-[10px] font-bold uppercase tracking-wider">You might also like (KNN)</span>
            </div>

            <div className="space-y-2">
                {similar.map((item) => (
                    <div
                        key={item.plant.id}
                        className="group flex items-center justify-between p-2 rounded-xl hover:bg-slate-50 transition-colors border border-transparent hover:border-slate-100"
                    >
                        <div className="flex items-center gap-3">
                            {item.plant.image_url ? (
                                <img
                                    src={item.plant.image_url}
                                    alt={item.plant.name}
                                    className="w-10 h-10 rounded-lg object-cover"
                                />
                            ) : (
                                <div className="w-10 h-10 rounded-lg bg-emerald-50 flex items-center justify-center">
                                    <span className="text-emerald-600 font-bold text-xs">{item.plant.name[0]}</span>
                                </div>
                            )}
                            <div>
                                <h5 className="text-sm font-bold text-slate-700 leading-tight">{item.plant.name}</h5>
                                <p className="text-[10px] text-slate-400 font-medium">{item.match_reason.replace('Matches: ', '')}</p>
                            </div>
                        </div>

                        <div className="flex items-center gap-2">
                            <span className="text-[10px] font-black text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded-full">
                                {item.similarity_score}%
                            </span>
                            <ChevronRight className="w-4 h-4 text-slate-300 group-hover:text-slate-900 transition-colors" />
                        </div>
                    </div>
                ))}
            </div>

            <div className="mt-3 flex items-center gap-1.5 text-[9px] text-slate-400 italic">
                <Info className="w-3 h-3" />
                Matches calculated using K-Nearest Neighbors in feature space.
            </div>
        </div>
    );
};
