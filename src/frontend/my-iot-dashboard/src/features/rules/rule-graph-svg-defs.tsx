import React from 'react';

export const RuleGraphSVGDefs: React.FC = () => {
    return (
        <svg width="0" height="0" className="absolute">
            <defs>
                <filter id="electric-glitch">
                    <feTurbulence type="turbulence" baseFrequency="0.05" numOctaves="2" result="turbulence">
                        <animate attributeName="baseFrequency" dur="0.1s" values="0.01;0.5;0.02"
                            repeatCount="indefinite"/>
                    </feTurbulence>
                    <feDisplacementMap in="SourceGraphic" in2="turbulence" scale="10" xChannelSelector="R"
                        yChannelSelector="G"/>
                </filter>
                <filter id="gooey-plasma">
                    <feGaussianBlur in="SourceGraphic" stdDeviation="4" result="blur"/>
                    <feColorMatrix in="blur" mode="matrix" values="
           1 0 0 0 0
           0 1 0 0 0
           0 0 1 0 0
           0 0 0 18 -7" result="goo"/>
                    <feBlend in="SourceGraphic" in2="goo"/>
                </filter>
                <marker id="my-arrow-001" markerWidth="40" markerHeight="40" refX="2" refY="3"
                    markerUnits="userSpaceOnUse" orient="auto" viewBox="0 0 12 12">
                    <path d="M 4 6, V 0, L 0 3, Z" style={{ fill: 'context-stroke' }}></path>
                </marker>
                <marker id="my-arrow-001-start" markerWidth="40" markerHeight="40" refX="2" refY="3"
                    markerUnits="userSpaceOnUse" orient="auto-start-reverse" viewBox="0 0 12 12">
                    <path d="M 4 6, V 0, L 0 3, Z" style={{ fill: 'context-stroke' }}></path>
                </marker>
            </defs>
        </svg>
    );
};
