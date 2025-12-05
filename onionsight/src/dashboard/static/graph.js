// Force graph for OnionSight Topology
function drawGraph() {
    d3.json("/topology").then(function(nodesData) {

        // Convert to D3 format
        let nodes = nodesData.map(n => ({
            id: n.node_id,
            role: n.role,
            ip: n.ip
        }));

        // Create random links just for structure
        let links = [];
        for (let i = 0; i < nodes.length - 1; i++) {
            links.push({
                source: nodes[i].id,
                target: nodes[i + 1].id
            });
        }

        const width = 900;
        const height = 500;

        const svg = d3
            .select("#graph")
            .append("svg")
            .attr("width", width)
            .attr("height", height);

        const roleColors = {
            "Guard": "#4aa8ff",
            "Middle": "#ffeb3b",
            "Exit": "#ff5757"
        };

        const simulation = d3
            .forceSimulation(nodes)
            .force("link", d3.forceLink(links).id(d => d.id).distance(90))
            .force("charge", d3.forceManyBody().strength(-150))
            .force("center", d3.forceCenter(width / 2, height / 2));

        const link = svg
            .append("g")
            .selectAll("line")
            .data(links)
            .enter()
            .append("line")
            .attr("stroke", "#666");

        const node = svg
            .append("g")
            .selectAll("circle")
            .data(nodes)
            .enter()
            .append("circle")
            .attr("r", 5)
            .attr("fill", d => roleColors[d.role] || "#fff")
            .call(
                d3.drag()
                    .on("start", dragStart)
                    .on("drag", dragging)
                    .on("end", dragEnd)
            );

        node.append("title").text(d => `${d.role}: ${d.ip}`);

        simulation.on("tick", () => {
            link
                .attr("x1", d => d.source.x)
                .attr("y1", d => d.source.y)
                .attr("x2", d => d.target.x)
                .attr("y2", d => d.target.y);

            node
                .attr("cx", d => d.x)
                .attr("cy", d => d.y);
        });

        function dragStart(event, d) {
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
        }

        function dragging(event, d) {
            d.fx = event.x;
            d.fy = event.y;
        }

        function dragEnd(event, d) {
            if (!event.active) simulation.alphaTarget(0);
            d.fx = null;
            d.fy = null;
        }
    });
}

drawGraph();

