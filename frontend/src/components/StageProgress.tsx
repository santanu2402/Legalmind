import React from 'react';
import { Check } from 'lucide-react';
import type { DebateStage } from '@/types';
import { getStageText } from '@/lib/utils';

interface StageProgressProps {
  currentStage: DebateStage;
}

const stages: DebateStage[] = ['opening', 'examination', 'cross', 'closing', 'verdict'];

export default function StageProgress({ currentStage }: StageProgressProps) {
  const currentIndex = stages.indexOf(currentStage);
  const isVerdictStage = currentStage === 'verdict';

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <h3 className="text-lg font-bold text-judicial-900 mb-4 text-center">
        Courtroom Proceedings
      </h3>
      
      <div className="flex items-center justify-between">
        {stages.map((stage, index) => {
          // If verdict is reached, show all stages as complete
          const isComplete = isVerdictStage ? true : index < currentIndex;
          const isCurrent = !isVerdictStage && index === currentIndex;
          const isUpcoming = !isVerdictStage && index > currentIndex;

          return (
            <React.Fragment key={stage}>
              {/* Stage Circle */}
              <div className="flex flex-col items-center flex-1">
                <div
                  className={`
                    w-12 h-12 rounded-full flex items-center justify-center
                    transition-all duration-300
                    ${isComplete ? 'bg-green-600 text-white' : ''}
                    ${isCurrent ? 'bg-judicial-800 text-white ring-4 ring-judicial-300' : ''}
                    ${isUpcoming ? 'bg-judicial-200 text-judicial-600' : ''}
                  `}
                >
                  {isComplete ? (
                    <Check className="w-6 h-6" />
                  ) : (
                    <span className="font-bold">{index + 1}</span>
                  )}
                </div>
                
                <p
                  className={`
                    mt-2 text-xs text-center font-medium
                    ${isCurrent ? 'text-judicial-900 font-bold' : 'text-judicial-600'}
                  `}
                >
                  {getStageText(stage)}
                </p>
              </div>

              {/* Connector Line */}
              {index < stages.length - 1 && (
                <div
                  className={`
                    h-1 flex-1 mx-2 rounded transition-all duration-300
                    ${index < currentIndex ? 'bg-green-600' : 'bg-judicial-200'}
                  `}
                />
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
}
