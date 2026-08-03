import React from 'react';

interface CitationBadgeProps {
  index: number;       // 1-based source number
  docName?: string;    // Optional document name for tooltip
  onHover?: (idx: number | null) => void;
  highlighted?: boolean;
}

export const CitationBadge: React.FC<CitationBadgeProps> = ({
  index,
  docName,
  onHover,
  highlighted,
}) => (
  <span
    className={`inline-flex items-center mx-0.5 px-1.5 py-0.5 rounded-md text-[10px] font-mono font-semibold cursor-pointer
      transition-all duration-150 select-none align-middle
      ${highlighted
        ? 'bg-indigo-500 text-white shadow-md shadow-indigo-500/40 scale-110'
        : 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 hover:bg-indigo-500/40 hover:text-indigo-100'
      }`}
    title={docName ? `Source ${index}: ${docName}` : `Source ${index}`}
    onMouseEnter={() => onHover?.(index)}
    onMouseLeave={() => onHover?.(null)}
    onClick={() => {
      const el = document.getElementById(`citation-${index}`);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        el.classList.add('ring-2', 'ring-indigo-400', 'ring-offset-1', 'ring-offset-transparent');
        setTimeout(() => el.classList.remove('ring-2', 'ring-indigo-400', 'ring-offset-1', 'ring-offset-transparent'), 1500);
      }
    }}
  >
    ↗ {index}
  </span>
);

/**
 * Parse raw answer text and replace [Source N] / [Source N] patterns
 * with CitationBadge components inline.
 */
export function parseAnswerWithCitations(
  text: string,
  sources: Array<{ document_name: string }>,
  hoveredCitation: number | null,
  onHover: (idx: number | null) => void,
): React.ReactNode[] {
  // Matches [Source 1], [Source 2], [Source 1][Source 3], etc.
  const parts = text.split(/(\[Source\s+\d+\])/gi);

  return parts.map((part, i) => {
    const match = part.match(/\[Source\s+(\d+)\]/i);
    if (match) {
      const idx = parseInt(match[1], 10);
      const src = sources[idx - 1];
      return (
        <CitationBadge
          key={`badge-${i}-${idx}`}
          index={idx}
          docName={src?.document_name}
          highlighted={hoveredCitation === idx}
          onHover={onHover}
        />
      );
    }
    return <React.Fragment key={`text-${i}`}>{part}</React.Fragment>;
  });
}
