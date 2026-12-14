/* 
    Graph to display IoT rules input-output relationship
    References:
        https://relation-graph.com/docs/start-react/
*/

import React, { useEffect } from 'react';
import { RGProvider, RelationGraph, RGHooks, RGJunctionPoint, RGNodeShape, RGLineShape } from '@relation-graph/react';
import type { JsonNode, JsonLine, RGOptions } from '@relation-graph/react';
import './rules-graph.scss'
import { RuleGraphSVGDefs } from './rule-graph-svg-defs';


const graphOptions: RGOptions = {
  showToolBar: false,
  wheelEventAction: 'none',
  dragEventAction: 'none',
  disableDragNode: true,
  disableDragLine: true,
  disableNodePointEvent: true,
  disableLinePointEvent: true,
  layout: { layoutName: 'tree', from: 'left', treeNodeGapH: 120, treeNodeGapV: 10 },
  defaultJunctionPoint: RGJunctionPoint.ltrb,
  defaultNodeShape: RGNodeShape.circle,
  defaultLineShape: RGLineShape.StandardCurve,
};

type RuleGraphProps = {
  rootId: string;
  nodes: JsonNode[];
  lines: JsonLine[];
  height?: number;
};



export const MOCK_RULES = [
  {
    id: 'r1',
    name: 'Humidity Tracker',
    rootId: 'a',
    nodes: [
      { id: 'a', text: 'Bedroom 1 Humidity' },
      { id: 'b', text: 'Humidity > 70%' },
      { id: 'c', text: 'Turn on dehumidifier' },
    ],
    lines: [
      { id: 'l1', from: 'a', to: 'b' },
      { id: 'l2', from: 'b', to: 'c' },
    ],
  },
];



function GraphInner({ rootId, nodes, lines, height = 140 }: RuleGraphProps) {
  const graphInstance = RGHooks.useGraphInstance();

  useEffect(() => {
    graphInstance.setJsonData({ rootId, nodes, lines });
  }, [graphInstance, rootId, nodes, lines]);

  // graphInstance.moveToCenter();
  // graphInstance.zoomToFit();
  // const canvasOffset = graphInstance.getOptions().canvasOffset;
  // graphInstance.setCanvasOffset(canvasOffset.x, canvasOffset.y + 100);

  return (
    // pointerEvents: 'none' means the graph can never grab the mouse, so the page scrolls normally over it
    <div style={{ width: '100%', height, pointerEvents: 'none' }}>
      <RelationGraph options={graphOptions} />
    </div>
  );
}

export default function RuleGraph(props: RuleGraphProps) {
  return (
    <RGProvider>
      <GraphInner {...props} />
    </RGProvider>
  );
}