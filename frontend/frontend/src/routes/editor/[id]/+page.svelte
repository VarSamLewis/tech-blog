<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { page } from '$app/stores';
  import { isAuthor } from '$lib/stores/auth';
  import { postsService, type UpdatePostData } from '$lib/services/posts';
  import MarkdownEditor from '$lib/components/blog/MarkdownEditor.svelte';
  import CodeSnippetManager, { type CodeSnippet } from '$lib/components/blog/CodeSnippetManager.svelte';
  import PostPreview from '$lib/components/blog/PostPreview.svelte';

  let postId = $page.params.id;
  let loading = true;
  let title = '';
  let slug = '';
  let excerpt = '';
  let content = '';
  let status: 'draft' | 'published' | 'archived' = 'draft';
  let snippets: CodeSnippet[] = [];
  let showPreview = false;

  let saving = false;
  let error: string | null = null;

  onMount(async () => {
    try {
      // Load post by ID
      const post = await postsService.getPostBySlug(postId); // TODO: Should be getById
      title = post.title;
      slug = post.slug;
      excerpt = post.excerpt || '';
      content = post.content;
      status = post.status;
      // TODO: Load code snippets
    } catch (err: any) {
      error = err.message || 'Failed to load post';
    } finally {
      loading = false;
    }
  });

  function handleContentChange(newContent: string) {
    content = newContent;
  }

  function handleSnippetsChange(newSnippets: CodeSnippet[]) {
    snippets = newSnippets;
  }

  async function updatePost() {
    if (!title.trim()) {
      error = 'Title is required';
      return;
    }

    if (!slug.trim()) {
      error = 'Slug is required';
      return;
    }

    if (!content.trim()) {
      error = 'Content is required';
      return;
    }

    saving = true;
    error = null;

    try {
      const updateData: UpdatePostData = {
        title: title.trim(),
        slug: slug.trim(),
        content: content.trim(),
        excerpt: excerpt.trim() || undefined,
      };

      const post = await postsService.updatePost(postId, updateData);

      // TODO: Update code snippets separately

      goto(`/blog/${post.slug}`);
    } catch (err: any) {
      error = err.message || 'Failed to update post';
    } finally {
      saving = false;
    }
  }

  async function handlePublish() {
    try {
      await postsService.publishPost(postId);
      status = 'published';
      await updatePost();
    } catch (err: any) {
      error = err.message || 'Failed to publish post';
    }
  }

  async function handleDelete() {
    if (!confirm('Are you sure you want to delete this post? This action cannot be undone.')) {
      return;
    }

    try {
      await postsService.deletePost(postId);
      goto('/blog');
    } catch (err: any) {
      error = err.message || 'Failed to delete post';
    }
  }
</script>

<svelte:head>
  <title>Edit Post - TechBlog</title>
</svelte:head>

{#if !$isAuthor}
  <div class="container mx-auto px-4 py-16">
    <div class="max-w-md mx-auto text-center">
      <h1 class="text-2xl font-bold text-gray-900 mb-4">Access Denied</h1>
      <p class="text-gray-600 mb-6">You need to be an author or admin to edit posts.</p>
      <a href="/" class="btn btn-primary">Go Home</a>
    </div>
  </div>
{:else if loading}
  <div class="container mx-auto px-4 py-16">
    <div class="flex items-center justify-center">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
    </div>
  </div>
{:else}
  <div class="container mx-auto px-4 py-8 max-w-7xl">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-gray-900 mb-2">Edit Post</h1>
      <p class="text-gray-600">Update your technical article</p>
    </div>

    <!-- Error Message -->
    {#if error}
      <div class="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
        <p class="text-red-800">{error}</p>
      </div>
    {/if}

    <!-- Editor Layout -->
    <div class="grid lg:grid-cols-2 gap-6">
      <!-- Left Column: Editor -->
      <div class="space-y-6">
        <!-- Basic Info Card -->
        <div class="card">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Post Information</h2>

          <div class="space-y-4">
            <div>
              <label for="title" class="block text-sm font-medium text-gray-700 mb-1">
                Title *
              </label>
              <input
                id="title"
                type="text"
                bind:value={title}
                class="input"
                placeholder="Enter post title..."
                required
              />
            </div>

            <div>
              <label for="slug" class="block text-sm font-medium text-gray-700 mb-1">
                Slug *
              </label>
              <input
                id="slug"
                type="text"
                bind:value={slug}
                class="input"
                placeholder="url-friendly-slug"
                required
              />
              <p class="text-xs text-gray-500 mt-1">
                URL: /blog/{slug || 'your-slug'}
              </p>
            </div>

            <div>
              <label for="excerpt" class="block text-sm font-medium text-gray-700 mb-1">
                Excerpt (optional)
              </label>
              <textarea
                id="excerpt"
                bind:value={excerpt}
                class="input"
                rows="3"
                placeholder="A short summary of your post..."
              ></textarea>
            </div>
          </div>
        </div>

        <!-- Content Editor -->
        <div>
          <h2 class="text-lg font-semibold text-gray-900 mb-3">Content</h2>
          <MarkdownEditor value={content} onChange={handleContentChange} />
        </div>

        <!-- Code Snippets -->
        <div>
          <CodeSnippetManager {snippets} onChange={handleSnippetsChange} />
        </div>
      </div>

      <!-- Right Column: Preview & Actions -->
      <div class="space-y-6">
        <!-- Actions Card -->
        <div class="card sticky top-4">
          <h2 class="text-lg font-semibold text-gray-900 mb-4">Actions</h2>

          <div class="space-y-3">
            <button
              type="button"
              on:click={() => (showPreview = !showPreview)}
              class="btn btn-secondary w-full"
            >
              {showPreview ? 'Hide Preview' : 'Show Preview'}
            </button>

            <button
              type="button"
              on:click={updatePost}
              disabled={saving}
              class="btn btn-primary w-full"
            >
              {saving ? 'Saving...' : 'Save Changes'}
            </button>

            {#if status === 'draft'}
              <button
                type="button"
                on:click={handlePublish}
                disabled={saving}
                class="btn btn-primary w-full"
              >
                Publish Post
              </button>
            {/if}

            <a href="/blog/{slug}" class="btn btn-secondary w-full text-center block">
              Cancel
            </a>

            <button
              type="button"
              on:click={handleDelete}
              class="btn btn-danger w-full"
            >
              Delete Post
            </button>
          </div>

          <!-- Status Info -->
          <div class="mt-4 pt-4 border-t border-gray-200">
            <p class="text-sm text-gray-600">
              Status: <span class="font-medium capitalize">{status}</span>
            </p>
          </div>
        </div>

        <!-- Preview -->
        {#if showPreview}
          <PostPreview {title} {content} {excerpt} />
        {/if}
      </div>
    </div>
  </div>
{/if}
