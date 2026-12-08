def leaves(node):
    if isinstance(node, int): return [node]
    return [value for child in node for value in leaves(child)]

def show_pruned(node):
    """A single pruned leaf prints as 18; a pruned subtree as (50,3)."""
    if isinstance(node, int): return str(node)
    return "(" + ",".join(map(str, leaves(node))) + ")"

def alpha_beta(node, maximizing, alpha, beta, pruned):
    if isinstance(node, int):
        return node, []

    best = float("-inf") if maximizing else float("inf")
    best_path = []
    for index, child in enumerate(node):
        value, path = alpha_beta(child, not maximizing, alpha, beta, pruned)
        better = value > best if maximizing else value < best
        if better:
            best, best_path = value, [index] + path

        if maximizing:
            alpha = max(alpha, best)      # MAX updates alpha
        else:
            beta = min(beta, best)        # MIN updates beta
        if alpha >= beta:                 # cutoff: skip the remaining children
            pruned.extend(node[index + 1:])
            break
    return best, best_path

tree = (((10, 9), (14, 18)), ((5, 4), (50, 3)))  # MAX -> MIN -> MAX -> leaves
pruned = []
value, path = alpha_beta(tree, True, float("-inf"), float("inf"), pruned)
print("Root value:", value)
print("Best first branch:", "left" if path[0] == 0 else "right")
print("Pruned leaves: [" + ", ".join(show_pruned(p) for p in pruned) + "]")