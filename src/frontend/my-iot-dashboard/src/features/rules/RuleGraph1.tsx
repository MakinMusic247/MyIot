/* 
    Graph to display IoT rules input-output relationship
    References:
        https://relation-graph.com/docs/start-react/
        https://relation-graph.com/examples/glowing-icon-node-tree/react/?fromGroupId=node
        https://relation-graph.com/examples/simulated-data-flow-path/?lang=react
*/


import React, { useEffect } from 'react';
import {
    RelationGraph,
    RGSlotOnNode,
    RGHooks,
    RGNodeShape,
    RGLineShape,
    RGJunctionPoint
} from '@relation-graph/react';
import type {
    RGJsonData,
    RGOptions,
    RGNodeSlotProps,
    JsonNode,
    JsonLine
} from '@relation-graph/react';
import './rule-graph1.scss';
import type { Rule } from '../../data/rules';


type RuleGraphProps = {
  rules: Rule[];
  height?: number;
};


/* Dimensions */
const NODE_W = 170;
const NODE_H = 44;
const COL_GAP = 230;   
const ROW_GAP = 70;    
const PAD = 30;


// const RuleGraph1: React.FC = () => {
export default function RuleGraph1({ rules, height = 140 }: RuleGraphProps) {

    const graphInstance = RGHooks.useGraphInstance();

    const graphOptions: RGOptions = {
        backgroundColor: 'transparent', //'#004466',
        defaultLineColor: 'rgba(255, 255, 255, 0.6)',
        defaultNodeColor: 'transparent',
        defaultNodeBorderWidth: 0,
        defaultNodeBorderColor: 'transparent',
        defaultNodeShape: RGNodeShape.circle,
        defaultLineShape: RGLineShape.StandardCurve,
        defaultJunctionPoint: RGJunctionPoint.lr,
        layout: { layoutName: 'fixed' },
        // layout: {
        //     layoutName: 'tree',
        //     from: 'left',
        //     treeNodeGapH: 100,
        //     treeNodeGapV: 10
        // },
        showToolBar: false,
        wheelEventAction: 'none',
        dragEventAction: 'none',
        disableDragNode: true,
        disableDragLine: true,
        disableNodePointEvent: true,
        disableLinePointEvent: true,
    };

    useEffect(() => {
        initializeGraph();
    }, []);

    const initializeGraph = async () => {
        const myJsonData: RGJsonData = RuleToRGJson(rules);

        await graphInstance.setJsonData(myJsonData);
        graphInstance.moveToCenter();
        graphInstance.zoomToFit();
    };

    return (
        <div className="my-graph">

            <RelationGraph options={graphOptions}>
                <RGSlotOnNode>
                    {(nodeSlotProps) => {
                        const { node } = nodeSlotProps;
                        return (
                            <div className="my-icon-node gap-2 flex rounded-full place-items-center justify-center">
                                {node.text}
                            </div>
                        );
                    }}
                </RGSlotOnNode>
            </RelationGraph>
        </div>
    );
};


function RuleToRGJson(rules: Rule[]): RGJsonData {

    const nodes: JsonNode[] = [];
    const lines: JsonLine[] = [];
    const size = { width: NODE_W, height: NODE_H, nodeShape: RGNodeShape.rect };

    // Create the nodes and lines from the rules
    rules.forEach((rule, row) => {
        const y = row * ROW_GAP;
        nodes.push(
            { id: `${rule.id}-mc`, text: `${rule.metric}`,  x: 0,           y, ...size },
            { id: `${rule.id}-op`, text: `${rule.operator}`,    x: COL_GAP,     y, ...size },
            { id: `${rule.id}-th`, text: `${rule.threshold}`,   x: COL_GAP * 2, y, ...size },
        );
        lines.push(
            { id: `${rule.id}-l1`, from: `${rule.id}-mc`, to: `${rule.id}-op` },
            { id: `${rule.id}-l2`, from: `${rule.id}-op`,   to: `${rule.id}-th` },
        );
    });

    // const json_nodes: JsonNode[] = [
    //     { id: 'metric', text: `${rule.metric}` },
    //     { id: 'operator', text: `${rule.operator}` },
    //     { id: 'threshold', text: `${rule.threshold}` },
    // ];
    // const json_lines: JsonLine[] = [
    //     { id: 'l1', from: 'metric', to: 'operator' },
    //     { id: 'l2', from: 'operator', to: 'threshold' },
    // ];


    const myJsonData: RGJsonData = {
        rootId: 'base',
        nodes: nodes,
        lines: lines
    }

    return myJsonData;
}


// export default RuleGraph1;
