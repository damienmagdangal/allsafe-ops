"""Small, deterministic CPU experiments. Only the functions here run during import."""

EXPERIMENTS = {}


def experiment(number):
    def register(fn):
        EXPERIMENTS[number] = fn
        return fn

    return register


@experiment(1)
def route_tickets(x):
    # An explicit rule sends tickets at or above the cutoff to a person.
    scores = [1, 2, 2, 4, 6]
    return sum(score >= x for score in scores)


@experiment(2)
def daily_events(x):
    events = [
        {"day": 1, "count": 4},
        {"day": 2, "count": 3},
        {"day": 4, "count": 7},
        {"day": 6, "count": 2},
    ]
    return sum(row["count"] for row in events if row["day"] <= x)


@experiment(3)
def unique_jobs(x):
    rows = ["A", "B", "A", None, "C", "D"]
    return len({job for job in rows[:x] if job is not None})


@experiment(4)
def median_latency(x):
    from statistics import median

    return median([2, 3, x, 7, 500])


@experiment(5)
def incident_share(x):
    confirmed = x
    other = 10 - x
    return 100 * confirmed // (confirmed + other)


@experiment(6)
def queue_score(x):
    features = [x, 2]
    weights = [3, 1]
    return sum(a * b for a, b in zip(features, weights))


@experiment(7)
def batch_score(x):
    rows = [[1, 2], [3, x], [1, 4]]
    weights = [2, 3]
    scores = [sum(a * b for a, b in zip(row, weights)) for row in rows]
    return max(scores)


@experiment(8)
def fit_step(x):
    # Loss = (weight - 10) ** 2. A single gradient step.
    weight = 0
    gradient = 2 * (weight - 10)
    return weight - (x / 10) * gradient


@experiment(9)
def training_mean(x):
    from statistics import mean

    train = [2, 4, x, 8]
    _held_out = [90, 91]
    return mean(train)


@experiment(10)
def majority_baseline(x):
    labels = [1] * x + [0] * (10 - x)
    return max(labels.count(0), labels.count(1)) * 10


@experiment(11)
def forecast_delay(x):
    intercept = 5
    slope = 3
    return intercept + slope * x


@experiment(12)
def classify(x):
    # Map each logit to a probability with the sigmoid.
    from math import exp

    logits = [-2, -1, 0, 1, 2, 3]
    return sum(1 / (1 + exp(-z)) >= x / 10 for z in logits)


@experiment(13)
def recall_percent(x):
    caught = x
    missed = 10 - x
    return caught * 100 / (caught + missed)


@experiment(14)
def mean_absolute_error(x):
    actual = [4, 6, 8, 10]
    prediction = [x, 6, 8, 8]
    return sum(abs(a - p) for a, p in zip(actual, prediction)) / len(actual)


@experiment(15)
def closest_delay(x):
    samples = [(1, 9), (3, 12), (5, 18)]
    closest = min(samples, key=lambda pair: abs(pair[0] - x))
    return closest[1]


@experiment(16)
def assign_cluster(x):
    centres = [1, 6]
    return min(centres, key=lambda c: (x - c) ** 2)


@experiment(17)
def rule_tree(x):
    # Age in days, number of retries
    jobs = [(1, 2), (4, 0), (6, 4), (2, 3), (3, 1)]
    return sum(age >= x and retries >= 1 for age, retries in jobs)


@experiment(18)
def neuron(x):
    z = 2 * x - 5
    return max(0, z)


@experiment(19)
def group_gap(x):
    # Each group has ten true incidents.
    a = 8 / 10
    b = x / 10
    return round(100 * abs(a - b))


@experiment(20)
def least_cost_path(x):
    # Edge cost in minutes. All costs are nonnegative.
    paths = {"direct": [7], "via cache": [x, 3], "via relay": [2, 6]}
    return min(sum(edges) for edges in paths.values())


@experiment(21)
def fold_score(x):
    from statistics import mean

    fold_accuracy = [80, 90, 50 + 5 * x, 80]
    return mean(fold_accuracy)


@experiment(22)
def ridge_weight(x):
    # Least squares with no intercept and a quadratic weight penalty.
    features = [1, 2]
    target = [3, 6]
    return round(
        sum(a * b for a, b in zip(features, target))
        / (sum(a * a for a in features) + x),
        2,
    )


@experiment(23)
def forest_vote(x):
    votes = [1] * x + [0] * (7 - x)
    return int(sum(votes) > len(votes) / 2)


@experiment(24)
def forecast(x):
    series = [2, 4, 6, 8, 10, 12]
    return sum(series[-x:]) / x


@experiment(25)
def robust_alerts(x):
    from statistics import median

    data = [2, 3, 4, 5, 6, 8, 80]
    centre = median(data)
    mad = median(abs(t - centre) for t in data)
    return sum(abs(t - centre) > x * mad for t in data)


@experiment(26)
def retained_variance(x):
    variances = [40, 25, 15, 10, 6, 4]
    return 100 * sum(variances[:x]) / sum(variances)


@experiment(27)
def posterior(x):
    # Of 100 real incidents, x are flagged. There are four false alarms.
    return round(100 * x / (x + 4), 2)


@experiment(28)
def policy_update(x):
    current, reward, discount = 4, 3, 0.5
    best_next = 8
    return current + x / 10 * (reward + discount * best_next - current)


@experiment(29)
def randomization(x):
    # Exhaustive sign flips for three paired differences.
    from itertools import product

    changes = [1, 2, x]
    scores = [
        sum(s * v for s, v in zip(signs, changes))
        for signs in product([-1, 1], repeat=3)
    ]
    return sum(abs(score) >= 5 for score in scores)


@experiment(30)
def ablation(x):
    baseline = [70, 72, 74]
    candidate = [74, 75, 74 + x]
    return round(sum(c - b for b, c in zip(baseline, candidate)) / 3, 2)


@experiment(31)
def dense_parameters(x):
    inputs, outputs = 8, 2
    return (inputs + 1) * x + (x + 1) * outputs


@experiment(32)
def chain_gradient(x):
    # y = (3*x)**2
    hidden = 3 * x
    return 2 * hidden * 3


@experiment(33)
def train_linear(x):
    # Model y=w*a. Update by the mean gradient on two samples.
    w = 0
    for _ in range(x):
        gradient = sum(2 * a * (w * a - b) for a, b in [(1, 2), (2, 4)]) / 2
        w -= 0.1 * gradient
    return round(w, 4)


@experiment(34)
def early_stop(x):
    validation = [9, 6, 4, 5, 7, 8]
    return min(validation[:x])


@experiment(35)
def edge_response(x):
    pixels = [1, 1, x, x, 1]
    kernel = [-1, 0, 1]
    return max(sum(w * v for w, v in zip(kernel, pixels[i : i + 3])) for i in range(3))


@experiment(36)
def augmentation(x):
    original = [[1, 2], [3, 4]]
    flipped = [row[::-1] for row in original]
    return (original if x % 2 == 0 else flipped)[0][0]


@experiment(37)
def recurrent_memory(x):
    state = 0
    for value in [8, 0, 0, 4, 0, 0][:x]:
        state = 0.5 * state + value
    return state


@experiment(38)
def attention(x):
    from math import exp

    # One query, two keys. Their unscaled dot products are x and 2.
    weights = [exp(x), exp(2)]
    values = [10, 0]
    return round(sum(w * v for w, v in zip(weights, values)) / sum(weights), 2)


@experiment(39)
def latent_error(x):
    sample = [x, 4]
    latent = sum(sample) / 2
    return sum((a - latent) ** 2 for a in sample)


@experiment(40)
def denoise(x):
    signal = 12
    for _ in range(x):
        estimated_noise = (signal - 4) / 2
        signal -= estimated_noise
    return signal


@experiment(41)
def context_budget(x):
    window, system, answer = 2048, 256, 512
    return window - system - answer - 200 * x


@experiment(42)
def embedding_search(x):
    from math import hypot

    query, doc = [x, 1], [1, 0]
    dot = sum(a * b for a, b in zip(query, doc))
    return round(dot / (hypot(*query) * hypot(*doc)), 3)


@experiment(43)
def sampling(x):
    from math import exp

    temperature = x / 2
    scores = [exp(logit / temperature) for logit in [2, 1, 0]]
    return round(100 * scores[0] / sum(scores), 2)


@experiment(44)
def validate_reply(x):
    responses = [
        {"team": "db"},
        {},
        {"team": "ops"},
        {"team": "admin"},
        {"team": None},
        {"team": "db", "action": "restart"},
    ]
    return sum(set(r) == {"team"} and r["team"] in ("db", "ops") for r in responses[:x])


@experiment(45)
def chunk_count(x):
    from math import ceil

    length, size, overlap = 100, 20, 2 * x
    return 1 + ceil((length - size) / (size - overlap))


@experiment(46)
def retrieve(x):
    query = {"backup", "disk"}
    docs = ["disk backup", "disk", "backup log", "queue", "errors", "dns"]
    ranked = sorted(range(len(docs)), key=lambda i: -len(query & set(docs[i].split())))
    relevant = {0, 2}
    return len(set(ranked[:x]) & relevant) * 100 / len(relevant)


@experiment(47)
def grounded_claims(x):
    allowed = {"cpu", "disk", "ram"}
    citations = ["cpu", "ram", None, "disk", "secret", "cpu"]
    return sum(c in allowed for c in citations[:x])


@experiment(48)
def adapter_size(x):
    rows, cols = 64, 32
    return x * (rows + cols)


@experiment(49)
def tool_gate(x):
    requests = ["read", "delete", "send", "read", "write", "read"]
    return sum(req == "read" for req in requests[:x])


@experiment(50)
def agent_budget(x):
    costs = [2, 1, 3, 2, 4, 2]
    budget = 9
    for i, cost in enumerate(costs[:x]):
        if cost > budget:
            return i
        budget -= cost
    return x


@experiment(51)
def model_memory(x):
    # Decimal GB. Four bits per parameter plus one GB of runtime space.
    return x * 4 / 8 + 1


@experiment(52)
def host_headroom(x):
    host_gib, reserve = 24, 6
    return host_gib - reserve - 3 * x


@experiment(53)
def throughput(x):
    generated, seconds = 120, x
    return generated / seconds


@experiment(54)
def batch_time(x):
    from math import ceil

    return ceil(12 / x) * (10 + 2 * x)


@experiment(55)
def cloud_budget(x):
    # Fictional rates in credits per thousand tokens.
    return (2 * 3 + 1 * 6) * x


@experiment(56)
def release_gate(x):
    # Quality points, milliseconds. Both limits must pass.
    trials = [(90, 40), (94, 70), (91, 45), (82, 20), (96, 35), (88, 30)]
    return sum(q >= 90 and ms <= 50 for q, ms in trials[:x])


@experiment(57)
def traffic_split(x):
    buckets = [4, 12, 23, 34, 45, 59, 85, 98]
    return sum(b < 10 * x for b in buckets)


@experiment(58)
def drift(x):
    # Probability mass in two disjoint categories.
    base = [0.2, 0.8]
    live = [x / 10, 1 - x / 10]
    return round(100 * sum(abs(a - b) for a, b in zip(base, live)) / 2)


@experiment(59)
def error_budget(x):
    # Target 99% success across 1,000 requests.
    return 10 - 2 * x


@experiment(60)
def recovery_time(x):
    detection, decision, restore, verification = 3, 2, x * 2, 4
    return detection + decision + restore + verification


@experiment(61)
def triage(x):
    scores = [1, 3, 4, 5, 6, 2]
    actual = [0, 0, 1, 0, 1, 1]
    missed = sum(score < x and label for score, label in zip(scores, actual))
    false = sum(score >= x and not label for score, label in zip(scores, actual))
    return 4 * missed + false


@experiment(62)
def compare_models(x):
    labels = [5, 10, 15, 20, 25, 30]
    baseline = [4, 6, 12, 17, 23, 34]
    candidate = [5, 9, 14, 28, 26, 29]

    def error(values):
        return sum(abs(y - p) for y, p in zip(labels[:x], values[:x]))

    return error(baseline) - error(candidate)


@experiment(63)
def train_sensor(x):
    w = 0
    for _ in range(x):
        gradient = 2 * (w - 3)
        w -= 0.25 * gradient
    return round((2 * w - 5) ** 2, 5)


@experiment(64)
def draft_reply(x):
    # Retrieve only permitted evidence. Stop if the budget is insufficient.
    docs = [("live", 2, True), ("private", 1, False), ("guide", 3, True)]
    chosen = []
    for name, size, allowed in docs:
        if allowed and size <= x:
            chosen.append(name)
            x -= size
    return len(chosen)


@experiment(65)
def serve(x):
    # Baseline processes 5 requests per minute. Each worker adds 3.
    demand = 20
    return max(0, demand - 5 - 3 * x)


@experiment(66)
def acceptance(x):
    # Verified sample for each build: recall %, p95 ms, unapproved actions.
    builds = [
        (85, 90, 0),
        (94, 140, 0),
        (96, 80, 1),
        (92, 95, 0),
        (93, 90, 1),
        (95, 110, 0),
    ]
    return sum(r >= 90 and ms <= 100 and actions == 0 for r, ms, actions in builds[:x])
