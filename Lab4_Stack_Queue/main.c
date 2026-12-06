#include <assert.h>
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int *data;
    int size;
    int capacity;
} IntStack;

static void stack_init(IntStack *s, int capacity) {
    s->data = malloc((size_t)capacity * sizeof(int));
    s->size = 0;
    s->capacity = capacity;
}

static void stack_push(IntStack *s, int value) {
    if (s->size == s->capacity) {
        s->capacity *= 2;
        s->data = realloc(s->data, (size_t)s->capacity * sizeof(int));
    }
    s->data[s->size++] = value;
}

static int stack_pop(IntStack *s) {
    assert(s->size > 0);
    return s->data[--s->size];
}

static int stack_top(const IntStack *s) {
    assert(s->size > 0);
    return s->data[s->size - 1];
}

static int stack_empty(const IntStack *s) {
    return s->size == 0;
}

static void stack_free(IntStack *s) {
    free(s->data);
    s->data = NULL;
    s->size = s->capacity = 0;
}

static int valid_parentheses(const char *s) {
    size_t n = strlen(s);
    char *stack = malloc(n + 1);
    size_t top = 0;

    for (size_t i = 0; i < n; ++i) {
        char c = s[i];
        if (c == '(' || c == '[' || c == '{') {
            stack[top++] = c;
        } else {
            char expected = c == ')' ? '(' : (c == ']' ? '[' : '{');
            if (top == 0 || stack[--top] != expected) {
                free(stack);
                return 0;
            }
        }
    }

    int result = top == 0;
    free(stack);
    return result;
}

typedef struct TreeNode {
    int value;
    struct TreeNode *left;
    struct TreeNode *right;
} TreeNode;

static TreeNode *tree_node(int value) {
    TreeNode *node = malloc(sizeof(*node));
    node->value = value;
    node->left = node->right = NULL;
    return node;
}

typedef struct {
    int *data;
    int size;
    int capacity;
} IntArray;

static void array_add(IntArray *a, int value) {
    if (a->size == a->capacity) {
        a->capacity = a->capacity ? a->capacity * 2 : 4;
        a->data = realloc(a->data, (size_t)a->capacity * sizeof(int));
    }
    a->data[a->size++] = value;
}

static IntArray inorder_traversal(TreeNode *root) {
    IntArray result = {NULL, 0, 0};
    TreeNode **nodes = malloc(101 * sizeof(*nodes));
    int top = 0;
    TreeNode *current = root;

    while (current || top > 0) {
        while (current) {
            nodes[top++] = current;
            current = current->left;
        }
        current = nodes[--top];
        array_add(&result, current->value);
        current = current->right;
    }

    free(nodes);
    return result;
}

static void free_tree(TreeNode *root) {
    if (!root) return;
    free_tree(root->left);
    free_tree(root->right);
    free(root);
}

typedef struct {
    int *values;
    int *minimums;
    int size;
    int capacity;
} MinStack;

static void min_stack_init(MinStack *s) {
    s->capacity = 8;
    s->size = 0;
    s->values = malloc(8 * sizeof(int));
    s->minimums = malloc(8 * sizeof(int));
}

static void min_stack_push(MinStack *s, int value) {
    if (s->size == s->capacity) {
        s->capacity *= 2;
        s->values = realloc(s->values, (size_t)s->capacity * sizeof(int));
        s->minimums = realloc(s->minimums, (size_t)s->capacity * sizeof(int));
    }
    s->values[s->size] = value;
    s->minimums[s->size] = s->size == 0 || value < s->minimums[s->size - 1]
        ? value : s->minimums[s->size - 1];
    ++s->size;
}

static void min_stack_pop(MinStack *s) {
    assert(s->size > 0);
    --s->size;
}

static int min_stack_top(const MinStack *s) {
    assert(s->size > 0);
    return s->values[s->size - 1];
}

static int min_stack_min(const MinStack *s) {
    assert(s->size > 0);
    return s->minimums[s->size - 1];
}

static void min_stack_free(MinStack *s) {
    free(s->values);
    free(s->minimums);
}

typedef struct {
    IntStack input;
    IntStack output;
} MyQueue;

static void queue_two_stacks_init(MyQueue *q) {
    stack_init(&q->input, 8);
    stack_init(&q->output, 8);
}

static void queue_two_stacks_push(MyQueue *q, int value) {
    stack_push(&q->input, value);
}

static void queue_two_stacks_transfer(MyQueue *q) {
    if (stack_empty(&q->output)) {
        while (!stack_empty(&q->input))
            stack_push(&q->output, stack_pop(&q->input));
    }
}

static int queue_two_stacks_pop(MyQueue *q) {
    queue_two_stacks_transfer(q);
    return stack_pop(&q->output);
}

static int queue_two_stacks_peek(MyQueue *q) {
    queue_two_stacks_transfer(q);
    return stack_top(&q->output);
}

static int queue_two_stacks_empty(const MyQueue *q) {
    return stack_empty(&q->input) && stack_empty(&q->output);
}

static void queue_two_stacks_free(MyQueue *q) {
    stack_free(&q->input);
    stack_free(&q->output);
}

typedef struct {
    char **data;
    int size;
    int capacity;
} StringStack;

static void string_stack_init(StringStack *s) {
    s->capacity = 8;
    s->size = 0;
    s->data = malloc(8 * sizeof(char *));
}

static void string_stack_push(StringStack *s, char *value) {
    if (s->size == s->capacity) {
        s->capacity *= 2;
        s->data = realloc(s->data, (size_t)s->capacity * sizeof(char *));
    }
    s->data[s->size++] = value;
}

static char *string_stack_pop(StringStack *s) {
    assert(s->size > 0);
    return s->data[--s->size];
}

static void string_stack_free(StringStack *s) {
    free(s->data);
}

typedef struct {
    char *data;
    size_t length;
    size_t capacity;
} StringBuilder;

static void builder_init(StringBuilder *b) {
    b->capacity = 16;
    b->length = 0;
    b->data = malloc(b->capacity);
    b->data[0] = '\0';
}

static void builder_reserve(StringBuilder *b, size_t extra) {
    while (b->length + extra + 1 > b->capacity)
        b->capacity *= 2;
    b->data = realloc(b->data, b->capacity);
}

static void builder_append_char(StringBuilder *b, char c) {
    builder_reserve(b, 1);
    b->data[b->length++] = c;
    b->data[b->length] = '\0';
}

static void builder_append_text(StringBuilder *b, const char *text) {
    size_t n = strlen(text);
    builder_reserve(b, n);
    memcpy(b->data + b->length, text, n + 1);
    b->length += n;
}

static void builder_append_repeated(StringBuilder *b, const char *text, int count) {
    size_t n = strlen(text);
    builder_reserve(b, n * (size_t)count);
    for (int i = 0; i < count; ++i) {
        memcpy(b->data + b->length, text, n);
        b->length += n;
    }
    b->data[b->length] = '\0';
}

static char *builder_take(StringBuilder *b) {
    char *result = b->data;
    b->data = NULL;
    b->length = b->capacity = 0;
    return result;
}

static char *decode_string(const char *s) {
    IntStack counts;
    StringStack prefixes;
    StringBuilder current;
    stack_init(&counts, 8);
    string_stack_init(&prefixes);
    builder_init(&current);

    int number = 0;
    for (size_t i = 0; s[i]; ++i) {
        if (isdigit((unsigned char)s[i])) {
            number = number * 10 + s[i] - '0';
        } else if (s[i] == '[') {
            stack_push(&counts, number);
            string_stack_push(&prefixes, builder_take(&current));
            number = 0;
            builder_init(&current);
        } else if (s[i] == ']') {
            int repeats = stack_pop(&counts);
            char *prefix = string_stack_pop(&prefixes);
            StringBuilder combined;
            builder_init(&combined);
            builder_append_text(&combined, prefix);
            builder_append_repeated(&combined, current.data, repeats);
            free(prefix);
            free(current.data);
            current = combined;
        } else {
            builder_append_char(&current, s[i]);
        }
    }

    char *answer = builder_take(&current);
    stack_free(&counts);
    string_stack_free(&prefixes);
    return answer;
}

static int eval_rpn(const char *tokens[], int count) {
    IntStack stack;
    stack_init(&stack, count > 2 ? count : 2);

    for (int i = 0; i < count; ++i) {
        const char *token = tokens[i];
        if (strlen(token) == 1 && strchr("+-*/", token[0])) {
            int right = stack_pop(&stack);
            int left = stack_pop(&stack);
            int value;
            switch (token[0]) {
                case '+': value = left + right; break;
                case '-': value = left - right; break;
                case '*': value = left * right; break;
                default: value = left / right; break;
            }
            stack_push(&stack, value);
        } else {
            stack_push(&stack, atoi(token));
        }
    }

    int result = stack_pop(&stack);
    stack_free(&stack);
    return result;
}

static int longest_valid_parentheses(const char *s) {
    int n = (int)strlen(s);
    IntStack stack;
    stack_init(&stack, n + 1);
    stack_push(&stack, -1);
    int best = 0;

    for (int i = 0; i < n; ++i) {
        if (s[i] == '(') {
            stack_push(&stack, i);
        } else {
            stack_pop(&stack);
            if (stack_empty(&stack)) {
                stack_push(&stack, i);
            } else {
                int length = i - stack_top(&stack);
                if (length > best) best = length;
            }
        }
    }

    stack_free(&stack);
    return best;
}

typedef struct {
    int *data;
    int capacity;
    int head;
    int size;
} IntQueue;

static void queue_init(IntQueue *q, int capacity) {
    q->capacity = capacity > 0 ? capacity : 8;
    q->data = malloc((size_t)q->capacity * sizeof(int));
    q->head = 0;
    q->size = 0;
}

static void queue_push(IntQueue *q, int value) {
    if (q->size == q->capacity) {
        int old_capacity = q->capacity;
        int new_capacity = q->capacity * 2;
        int *new_data = malloc((size_t)new_capacity * sizeof(int));
        for (int i = 0; i < q->size; ++i)
            new_data[i] = q->data[(q->head + i) % old_capacity];
        free(q->data);
        q->data = new_data;
        q->capacity = new_capacity;
        q->head = 0;
    }
    int tail = (q->head + q->size) % q->capacity;
    q->data[tail] = value;
    ++q->size;
}

static int queue_pop(IntQueue *q) {
    assert(q->size > 0);
    int value = q->data[q->head];
    q->head = (q->head + 1) % q->capacity;
    --q->size;
    return value;
}

static int queue_front(const IntQueue *q) {
    assert(q->size > 0);
    return q->data[q->head];
}

static int queue_empty(const IntQueue *q) {
    return q->size == 0;
}

static void queue_free(IntQueue *q) {
    free(q->data);
}

static int first_unique_index(const char *s) {
    int count[26] = {0};
    for (const char *p = s; *p; ++p) ++count[*p - 'a'];
    for (int i = 0; s[i]; ++i)
        if (count[s[i] - 'a'] == 1) return i;
    return -1;
}

typedef struct {
    IntQueue first;
    IntQueue second;
} MyStack;

static void my_stack_init(MyStack *s) {
    queue_init(&s->first, 8);
    queue_init(&s->second, 8);
}

static void my_stack_push(MyStack *s, int value) {
    queue_push(&s->second, value);
    while (!queue_empty(&s->first))
        queue_push(&s->second, queue_pop(&s->first));
    IntQueue temp = s->first;
    s->first = s->second;
    s->second = temp;
}

static int my_stack_pop(MyStack *s) {
    return queue_pop(&s->first);
}

static int my_stack_top(const MyStack *s) {
    return queue_front(&s->first);
}

static int my_stack_empty(const MyStack *s) {
    return queue_empty(&s->first);
}

static void my_stack_free(MyStack *s) {
    queue_free(&s->first);
    queue_free(&s->second);
}

static int recent_counter_ping(IntQueue *requests, int t) {
    queue_push(requests, t);
    while (!queue_empty(requests) && queue_front(requests) < t - 3000)
        queue_pop(requests);
    return requests->size;
}

typedef struct {
    int *data;
    int capacity;
    int front;
    int size;
} CircularDeque;

static void deque_init(CircularDeque *d, int capacity) {
    d->data = malloc((size_t)capacity * sizeof(int));
    d->capacity = capacity;
    d->front = 0;
    d->size = 0;
}

static int deque_empty(const CircularDeque *d) { return d->size == 0; }
static int deque_full(const CircularDeque *d) { return d->size == d->capacity; }

static int deque_insert_front(CircularDeque *d, int value) {
    if (deque_full(d)) return 0;
    d->front = (d->front - 1 + d->capacity) % d->capacity;
    d->data[d->front] = value;
    ++d->size;
    return 1;
}

static int deque_insert_last(CircularDeque *d, int value) {
    if (deque_full(d)) return 0;
    int index = (d->front + d->size) % d->capacity;
    d->data[index] = value;
    ++d->size;
    return 1;
}

static int deque_delete_front(CircularDeque *d) {
    if (deque_empty(d)) return 0;
    d->front = (d->front + 1) % d->capacity;
    --d->size;
    return 1;
}

static int deque_delete_last(CircularDeque *d) {
    if (deque_empty(d)) return 0;
    --d->size;
    return 1;
}

static int deque_get_front(const CircularDeque *d) {
    return deque_empty(d) ? -1 : d->data[d->front];
}

static int deque_get_rear(const CircularDeque *d) {
    if (deque_empty(d)) return -1;
    int index = (d->front + d->size - 1) % d->capacity;
    return d->data[index];
}

static void deque_free(CircularDeque *d) { free(d->data); }

typedef CircularDeque CircularQueue;

static int circular_enqueue(CircularQueue *q, int value) {
    return deque_insert_last(q, value);
}

static int circular_dequeue(CircularQueue *q) {
    return deque_delete_front(q);
}

static int circular_rear(const CircularQueue *q) {
    return deque_get_rear(q);
}

static int window_matches(const char *target, int start, const char *stamp, int length) {
    int useful = 0;
    for (int j = 0; j < length; ++j) {
        if (target[start + j] == '?') continue;
        if (target[start + j] != stamp[j]) return 0;
        useful = 1;
    }
    return useful;
}

static IntArray moves_to_stamp(const char *stamp, const char *target) {
    int stamp_length = (int)strlen(stamp);
    int target_length = (int)strlen(target);
    char *work = malloc((size_t)target_length + 1);
    strcpy(work, target);
    int *visited = calloc((size_t)(target_length - stamp_length + 1), sizeof(int));
    IntArray result = {NULL, 0, 0};
    int remaining = target_length;

    while (remaining > 0) {
        int changed = 0;
        for (int i = 0; i <= target_length - stamp_length; ++i) {
            if (!visited[i] && window_matches(work, i, stamp, stamp_length)) {
                visited[i] = 1;
                for (int j = 0; j < stamp_length; ++j) {
                    if (work[i + j] != '?') {
                        work[i + j] = '?';
                        --remaining;
                    }
                }
                array_add(&result, i);
                changed = 1;
            }
        }
        if (!changed) break;
    }

    if (remaining != 0) {
        result.size = 0;
    } else {
        for (int i = 0; i < result.size / 2; ++i) {
            int temp = result.data[i];
            result.data[i] = result.data[result.size - 1 - i];
            result.data[result.size - 1 - i] = temp;
        }
    }

    free(work);
    free(visited);
    return result;
}

static IntArray sliding_window_max(const int *nums, int n, int k) {
    IntArray result = {NULL, 0, 0};
    int *dq = malloc((size_t)n * sizeof(int));
    int front = 0, back = 0;

    for (int i = 0; i < n; ++i) {
        while (front < back && dq[front] <= i - k) ++front;
        while (front < back && nums[dq[back - 1]] <= nums[i]) --back;
        dq[back++] = i;
        if (i >= k - 1) array_add(&result, nums[dq[front]]);
    }

    free(dq);
    return result;
}

static int constrained_subset_sum(const int *nums, int n, int k) {
    int *dp = malloc((size_t)n * sizeof(int));
    int *dq = malloc((size_t)n * sizeof(int));
    int front = 0, back = 0;
    int answer = nums[0];

    for (int i = 0; i < n; ++i) {
        while (front < back && dq[front] < i - k) ++front;
        dp[i] = nums[i] + (front < back && dp[dq[front]] > 0 ? dp[dq[front]] : 0);
        while (front < back && dp[dq[back - 1]] <= dp[i]) --back;
        dq[back++] = i;
        if (dp[i] > answer) answer = dp[i];
    }

    free(dp);
    free(dq);
    return answer;
}

static void test_stack_tasks(void) {
    assert(valid_parentheses("()[]{}"));
    assert(!valid_parentheses("(]"));

    TreeNode *root = tree_node(1);
    root->right = tree_node(2);
    root->right->left = tree_node(3);
    IntArray traversal = inorder_traversal(root);
    assert(traversal.size == 3 && traversal.data[0] == 1 && traversal.data[1] == 3 && traversal.data[2] == 2);
    free(traversal.data);
    free_tree(root);

    MinStack min_stack;
    min_stack_init(&min_stack);
    min_stack_push(&min_stack, -2);
    min_stack_push(&min_stack, 0);
    min_stack_push(&min_stack, -3);
    assert(min_stack_min(&min_stack) == -3);
    min_stack_pop(&min_stack);
    assert(min_stack_top(&min_stack) == 0 && min_stack_min(&min_stack) == -2);
    min_stack_free(&min_stack);

    MyQueue queue;
    queue_two_stacks_init(&queue);
    queue_two_stacks_push(&queue, 1);
    queue_two_stacks_push(&queue, 2);
    assert(queue_two_stacks_peek(&queue) == 1 && queue_two_stacks_pop(&queue) == 1);
    assert(!queue_two_stacks_empty(&queue));
    queue_two_stacks_free(&queue);

    char *decoded = decode_string("3[a2[c]]");
    assert(strcmp(decoded, "accaccacc") == 0);
    free(decoded);

    const char *tokens[] = {"2", "1", "+", "3", "*"};
    assert(eval_rpn(tokens, 5) == 9);
    assert(longest_valid_parentheses(")()())") == 4);
}

static void test_queue_tasks(void) {
    assert(first_unique_index("leopard") == 0);
    assert(first_unique_index("loveleopard") == 2);
    assert(first_unique_index("aabb") == -1);

    MyStack stack;
    my_stack_init(&stack);
    my_stack_push(&stack, 1);
    my_stack_push(&stack, 2);
    assert(my_stack_top(&stack) == 2 && my_stack_pop(&stack) == 2);
    assert(!my_stack_empty(&stack));
    my_stack_free(&stack);

    IntQueue requests;
    queue_init(&requests, 4);
    assert(recent_counter_ping(&requests, 1) == 1);
    assert(recent_counter_ping(&requests, 100) == 2);
    assert(recent_counter_ping(&requests, 3001) == 3);
    assert(recent_counter_ping(&requests, 3002) == 3);
    queue_free(&requests);

    IntQueue stress_queue;
    queue_init(&stress_queue, 2);
    queue_push(&stress_queue, 1);
    queue_push(&stress_queue, 2);
    assert(queue_pop(&stress_queue) == 1);
    queue_push(&stress_queue, 3);
    queue_push(&stress_queue, 4);
    assert(queue_pop(&stress_queue) == 2);
    assert(queue_pop(&stress_queue) == 3);
    assert(queue_pop(&stress_queue) == 4);
    queue_free(&stress_queue);

    CircularDeque deque;
    deque_init(&deque, 3);
    assert(deque_insert_last(&deque, 1));
    assert(deque_insert_last(&deque, 2));
    assert(deque_insert_front(&deque, 3));
    assert(!deque_insert_front(&deque, 4));
    assert(deque_get_rear(&deque) == 2);
    assert(deque_delete_last(&deque));
    assert(deque_insert_front(&deque, 4));
    assert(deque_get_front(&deque) == 4);
    deque_free(&deque);

    CircularQueue circular_queue;
    deque_init(&circular_queue, 3);
    assert(circular_enqueue(&circular_queue, 1));
    assert(circular_enqueue(&circular_queue, 2));
    assert(circular_enqueue(&circular_queue, 3));
    assert(!circular_enqueue(&circular_queue, 4));
    assert(circular_rear(&circular_queue) == 3);
    assert(circular_dequeue(&circular_queue));
    assert(circular_enqueue(&circular_queue, 4));
    assert(circular_rear(&circular_queue) == 4);
    deque_free(&circular_queue);

    IntArray stamps = moves_to_stamp("abc", "ababc");
    assert(stamps.size > 0);
    free(stamps.data);

    int nums[] = {1,3,-1,-3,5,3,6,7};
    IntArray maxima = sliding_window_max(nums, 8, 3);
    int expected[] = {3,3,5,5,6,7};
    assert(maxima.size == 6);
    for (int i = 0; i < 6; ++i) assert(maxima.data[i] == expected[i]);
    free(maxima.data);

    int sequence[] = {10,2,-10,5,20};
    assert(constrained_subset_sum(sequence, 5, 2) == 37);
}

int main(void) {
    test_stack_tasks();
    test_queue_tasks();
    puts("Lab 4: all Stack and Queue tests passed.");
    return 0;
}

