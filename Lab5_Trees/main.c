#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct TreeNode {
    int value;
    struct TreeNode *left;
    struct TreeNode *right;
} TreeNode;

static TreeNode *node_new(int value) {
    TreeNode *node = malloc(sizeof(*node));
    node->value = value;
    node->left = node->right = NULL;
    return node;
}

static void tree_free(TreeNode *root) {
    if (!root) return;
    tree_free(root->left);
    tree_free(root->right);
    free(root);
}

/* 1. Same Tree */

static int same_tree(const TreeNode *p, const TreeNode *q) {
    if (!p || !q) return p == q;
    return p->value == q->value &&
           same_tree(p->left, q->left) &&
           same_tree(p->right, q->right);
}

/* 2. Symmetric Tree */

static int mirror_tree(const TreeNode *left, const TreeNode *right) {
    if (!left || !right) return left == right;
    return left->value == right->value &&
           mirror_tree(left->left, right->right) &&
           mirror_tree(left->right, right->left);
}

static int is_symmetric(const TreeNode *root) {
    return !root || mirror_tree(root->left, root->right);
}

/* 3. Invert Binary Tree */

static TreeNode *invert_tree(TreeNode *root) {
    if (!root) return NULL;
    TreeNode *temp = root->left;
    root->left = invert_tree(root->right);
    root->right = invert_tree(temp);
    return root;
}

/* 4. Kth Smallest in a BST */

static int kth_smallest(const TreeNode *root, int k) {
    const TreeNode **stack = malloc(10001 * sizeof(*stack));
    int top = 0;
    const TreeNode *current = root;

    while (current || top > 0) {
        while (current) {
            stack[top++] = current;
            current = current->left;
        }
        current = stack[--top];
        if (--k == 0) {
            int answer = current->value;
            free(stack);
            return answer;
        }
        current = current->right;
    }

    free(stack);
    return -1;
}

/* String builder */

typedef struct {
    char *data;
    size_t length;
    size_t capacity;
} StringBuilder;

static void builder_init(StringBuilder *b) {
    b->capacity = 32;
    b->length = 0;
    b->data = malloc(b->capacity);
    b->data[0] = '\0';
}

static void builder_reserve(StringBuilder *b, size_t extra) {
    while (b->length + extra + 1 > b->capacity)
        b->capacity *= 2;
    b->data = realloc(b->data, b->capacity);
}

static void builder_append_text(StringBuilder *b, const char *text) {
    size_t n = strlen(text);
    builder_reserve(b, n);
    memcpy(b->data + b->length, text, n + 1);
    b->length += n;
}

static void builder_append_int(StringBuilder *b, int value) {
    char buffer[32];
    snprintf(buffer, sizeof(buffer), "%d", value);
    builder_append_text(b, buffer);
}

/* 5. Serialize and Deserialize */

static void serialize_node(const TreeNode *root, StringBuilder *b) {
    if (!root) {
        builder_append_text(b, "#,");
        return;
    }
    builder_append_int(b, root->value);
    builder_append_text(b, ",");
    serialize_node(root->left, b);
    serialize_node(root->right, b);
}

static char *serialize_tree(const TreeNode *root) {
    StringBuilder b;
    builder_init(&b);
    serialize_node(root, &b);
    return b.data;
}

static TreeNode *deserialize_node(const char *data, int *position) {
    if (data[*position] == '#') {
        while (data[*position] && data[*position] != ',') ++*position;
        if (data[*position] == ',') ++*position;
        return NULL;
    }

    char *end = NULL;
    long value = strtol(data + *position, &end, 10);
    *position = (int)(end - data);
    if (data[*position] == ',') ++*position;

    TreeNode *root = node_new((int)value);
    root->left = deserialize_node(data, position);
    root->right = deserialize_node(data, position);
    return root;
}

static TreeNode *deserialize_tree(const char *data) {
    int position = 0;
    return deserialize_node(data, &position);
}

/* 6. Binary Tree Maximum Path Sum */

static int max_path_down(const TreeNode *root, int *best) {
    if (!root) return 0;
    int left = max_path_down(root->left, best);
    int right = max_path_down(root->right, best);
    if (left < 0) left = 0;
    if (right < 0) right = 0;

    int through = root->value + left + right;
    if (through > *best) *best = through;

    return root->value + (left > right ? left : right);
}

static int max_path_sum(const TreeNode *root) {
    int best = INT_MIN;
    max_path_down(root, &best);
    return best;
}

/* 7. Binary Tree Cameras */

enum CameraState {
    NOT_COVERED = 0,
    COVERED = 1,
    HAS_CAMERA = 2
};

static int camera_count;

static int camera_state(const TreeNode *root) {
    if (!root) return COVERED;

    int left = camera_state(root->left);
    int right = camera_state(root->right);

    if (left == NOT_COVERED || right == NOT_COVERED) {
        ++camera_count;
        return HAS_CAMERA;
    }
    if (left == HAS_CAMERA || right == HAS_CAMERA)
        return COVERED;
    return NOT_COVERED;
}

static int min_camera_cover(TreeNode *root) {
    camera_count = 0;
    if (camera_state(root) == NOT_COVERED) ++camera_count;
    return camera_count;
}

/* 8. Vertical Traversal */

typedef struct {
    int value;
    int row;
    int column;
} Entry;

static void collect_vertical(const TreeNode *root, int row, int column,
                             Entry *entries, int *size) {
    if (!root) return;
    entries[*size] = (Entry){root->value, row, column};
    ++*size;
    collect_vertical(root->left, row + 1, column - 1, entries, size);
    collect_vertical(root->right, row + 1, column + 1, entries, size);
}

static int compare_entries(const void *a, const void *b) {
    const Entry *x = a;
    const Entry *y = b;
    if (x->column != y->column) return x->column - y->column;
    if (x->row != y->row) return x->row - y->row;
    return x->value - y->value;
}

static char *vertical_traversal(const TreeNode *root) {
    Entry *entries = malloc(10001 * sizeof(*entries));
    int size = 0;
    collect_vertical(root, 0, 0, entries, &size);
    qsort(entries, (size_t)size, sizeof(*entries), compare_entries);

    StringBuilder result;
    builder_init(&result);
    builder_append_text(&result, "[");

    for (int i = 0; i < size; ++i) {
        if (i == 0 || entries[i].column != entries[i - 1].column)
            builder_append_text(&result, i == 0 ? "[" : "],[");
        else
            builder_append_text(&result, ",");
        builder_append_int(&result, entries[i].value);
    }

    builder_append_text(&result, size == 0 ? "]" : "]]");
    free(entries);
    return result.data;
}

/* 9. Recover Tree from Preorder Traversal */

static TreeNode *recover_node(const char *traversal, int *position, int depth) {
    int start = *position;
    int dashes = 0;
    while (traversal[*position] == '-') {
        ++dashes;
        ++*position;
    }

    if (dashes != depth || traversal[*position] == '\0') {
        *position = start;
        return NULL;
    }

    int value = 0;
    while (traversal[*position] >= '0' && traversal[*position] <= '9') {
        value = value * 10 + traversal[*position] - '0';
        ++*position;
    }

    TreeNode *root = node_new(value);
    root->left = recover_node(traversal, position, depth + 1);
    root->right = recover_node(traversal, position, depth + 1);
    return root;
}

static TreeNode *recover_from_preorder(const char *traversal) {
    int position = 0;
    return recover_node(traversal, &position, 0);
}

/* Tests */

static TreeNode *tree_123(void) {
    TreeNode *root = node_new(1);
    root->left = node_new(2);
    root->right = node_new(3);
    return root;
}

static void test_same_and_symmetric(void) {
    TreeNode *a = tree_123();
    TreeNode *b = tree_123();
    assert(same_tree(a, b));

    b->right->value = 4;
    assert(!same_tree(a, b));
    tree_free(a);
    tree_free(b);

    TreeNode *symmetric = node_new(1);
    symmetric->left = node_new(2);
    symmetric->right = node_new(2);
    symmetric->left->left = node_new(3);
    symmetric->left->right = node_new(4);
    symmetric->right->left = node_new(4);
    symmetric->right->right = node_new(3);
    assert(is_symmetric(symmetric));
    tree_free(symmetric);
}

static void test_invert_and_bst(void) {
    TreeNode *root = node_new(4);
    root->left = node_new(2);
    root->right = node_new(7);
    root->left->left = node_new(1);
    root->left->right = node_new(3);
    root->right->left = node_new(6);
    root->right->right = node_new(9);
    invert_tree(root);
    assert(root->left->value == 7 && root->right->value == 2);
    tree_free(root);

    TreeNode *bst = node_new(3);
    bst->left = node_new(1);
    bst->right = node_new(4);
    bst->left->right = node_new(2);
    assert(kth_smallest(bst, 1) == 1);
    assert(kth_smallest(bst, 3) == 3);
    tree_free(bst);
}

static void test_serialization(void) {
    TreeNode *root = node_new(1);
    root->left = node_new(2);
    root->right = node_new(3);
    root->right->left = node_new(4);
    root->right->right = node_new(5);

    char *serialized = serialize_tree(root);
    TreeNode *copy = deserialize_tree(serialized);
    assert(same_tree(root, copy));
    free(serialized);
    tree_free(root);
    tree_free(copy);
}

static void test_advanced_tree_tasks(void) {
    TreeNode *root = node_new(-10);
    root->left = node_new(9);
    root->right = node_new(20);
    root->right->left = node_new(15);
    root->right->right = node_new(7);
    assert(max_path_sum(root) == 42);
    tree_free(root);

    TreeNode *camera_tree = node_new(0);
    camera_tree->left = node_new(0);
    camera_tree->left->left = node_new(0);
    camera_tree->left->right = node_new(0);
    assert(min_camera_cover(camera_tree) == 1);
    tree_free(camera_tree);

    TreeNode *vertical = node_new(3);
    vertical->left = node_new(9);
    vertical->right = node_new(20);
    vertical->right->left = node_new(15);
    vertical->right->right = node_new(7);
    char *vertical_result = vertical_traversal(vertical);
    assert(strcmp(vertical_result, "[[9],[3,15],[20],[7]]") == 0);
    free(vertical_result);
    tree_free(vertical);

    TreeNode *recovered = recover_from_preorder("1-2--3--4-5--6--7");
    TreeNode *expected = node_new(1);
    expected->left = node_new(2);
    expected->right = node_new(5);
    expected->left->left = node_new(3);
    expected->left->right = node_new(4);
    expected->right->left = node_new(6);
    expected->right->right = node_new(7);
    assert(same_tree(recovered, expected));
    tree_free(recovered);
    tree_free(expected);
}

int main(void) {
    test_same_and_symmetric();
    test_invert_and_bst();
    test_serialization();
    test_advanced_tree_tasks();
    puts("Lab 5: all Binary Tree tests passed.");
    return 0;
}

