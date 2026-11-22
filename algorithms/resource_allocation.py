
def allocate_resources(hospitals, total_resources):
    """
    Allocate limited resources among hospitals
    using Dynamic Programming (0/1 Knapsack).
    """

    n = len(hospitals)

    # DP table
    dp = [
        [0 for _ in range(total_resources + 1)]
        for _ in range(n + 1)
    ]

    # Build DP table
    for i in range(1, n + 1):

        resources = hospitals[i - 1]["required_resources"]
        priority = hospitals[i - 1]["priority"]

        for capacity in range(total_resources + 1):

            # Do not allocate resources
            dp[i][capacity] = dp[i - 1][capacity]

            # Allocate resources if possible
            if resources <= capacity:
                dp[i][capacity] = max(
                    dp[i][capacity],
                    priority + dp[i - 1][capacity - resources]
                )

    # Find selected hospitals
    selected = []
    capacity = total_resources

    for i in range(n, 0, -1):

        if dp[i][capacity] != dp[i - 1][capacity]:

            hospital = hospitals[i - 1]
            selected.append(hospital["name"])

            capacity -= hospital["required_resources"]

    selected.reverse()

    return selected, dp[n][total_resources]
