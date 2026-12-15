
# Algorithm Complexity Analysis

| Algorithm | Time Complexity | Space Complexity | Reason |
|---|---|---|---|
| binary_search | O(log n) | O(1) | Divides the search range into half during each iteration. |
| merge_sort | O(n log n) | O(n) | Divides the list recursively and merges the sorted parts. |
| find_duplicates | O(n) average for detection | O(n) | Uses sets to identify repeated IDs without nested loops. Sorting the final duplicate IDs adds O(d log d), where d is the number of distinct duplicates. |
| top_k_heaviest | O(n log k) when k < n | O(k) | Uses a heap to select the k heaviest parcels. When k >= n, sorting all parcels takes O(n log n). |
| shortest_route | O((V + E) log V) | O(V) | Uses Dijkstra's algorithm with a priority queue to find the shortest path. |

## Explanation

- n represents the number of input elements.
- k represents the number of heaviest parcels required.
- d represents the number of distinct duplicate IDs.
- V represents the number of towns (vertices).
- E represents the number of roads (edges).

The algorithms use appropriate data structures to improve efficiency and avoid unnecessary operations.
