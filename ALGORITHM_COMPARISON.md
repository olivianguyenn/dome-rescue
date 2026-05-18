This project compares three resource allocation algorithms for search-and-rescue dispatch in Yosemite’s Half Dome environment: Greedy Sequential, Hungarian Munkres, and a Domain-Aware Heuristic.

The Greedy Sequential algorithm assigns each emergency the best available resource in priority order. It is very fast (O(n·m)) and well-suited for real-time dispatch, but it only makes locally optimal decisions and may miss better global assignments.

The Hungarian Munkres algorithm solves the assignment problem optimally using a global cost matrix. It guarantees the best overall allocation (O(n³)), but its higher computational cost makes it more suitable for smaller or batch scenarios rather than continuous real-time operations.

The Domain-Aware Heuristic improves the greedy approach by incorporating search-and-rescue domain knowledge such as terrain elevation, helicopter priority at high altitude, and equipment specialization. It maintains near real-time performance while producing higher-quality, context-aware assignments.

Overall, the results show a trade-off between speed and optimality. Greedy is fastest but less optimal, Hungarian is optimal but slower, and the Domain-Aware heuristic provides a balanced solution that performs best in realistic SAR conditions by combining efficiency with domain-specific intelligence.