<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { postsService, type Post } from '$lib/services/posts';
  import { marked } from 'marked';
  import { formatDistance } from 'date-fns';
  import ClientExecutor from '$lib/components/code/ClientExecutor.svelte';
  import ServerExecutor from '$lib/components/code/ServerExecutor.svelte';

  let post: Post | null = null;
  let loading = true;
  let error: string | null = null;

  $: slug = $page.params.slug;

  async function loadPost() {
    loading = true;
    error = null;

    try {
      post = await postsService.getPostBySlug(slug);
    } catch (err: any) {
      error = err.message || 'Failed to load post';
    } finally {
      loading = false;
    }
  }

  onMount(() => {
    loadPost();
  });

  $: publishedDate = post?.published_at
    ? formatDistance(new Date(post.published_at), new Date(), { addSuffix: true })
    : null;

  $: htmlContent = post?.content ? marked.parse(post.content) : '';
</script>

<svelte:head>
  {#if post}
    <title>{post.title} - TechBlog</title>
    <meta name="description" content={post.excerpt || post.title} />
  {/if}
</svelte:head>

<div class="container mx-auto px-4 py-8 max-w-4xl">
  <!-- Loading State -->
  {#if loading}
    <div class="flex items-center justify-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
    </div>
  {/if}

  <!-- Error State -->
  {#if error}
    <div class="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
      <p class="text-red-800">{error}</p>
      <a href="/blog" class="btn btn-secondary mt-2">
        Back to Blog
      </a>
    </div>
  {/if}

  <!-- Post Content -->
  {#if post}
    <article>
      <!-- Header -->
      <header class="mb-8">
        <h1 class="text-4xl font-bold text-gray-900 mb-4">{post.title}</h1>

        <!-- Meta -->
        <div class="flex items-center space-x-4 text-sm text-gray-600">
          <div class="flex items-center space-x-2">
            <span class="font-medium text-gray-900">{post.author.display_name}</span>
          </div>
          {#if publishedDate}
            <span>•</span>
            <span>{publishedDate}</span>
          {/if}
          <span>•</span>
          <div class="flex items-center space-x-1">
            <svg
              class="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
              />
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"
              />
            </svg>
            <span>{post.view_count}</span>
          </div>
        </div>

        <!-- Tags -->
        {#if post.tags.length > 0}
          <div class="flex flex-wrap gap-2 mt-4">
            {#each post.tags as tag}
              <a
                href="/blog?tag={tag.slug}"
                class="px-3 py-1 text-sm font-medium rounded-full bg-primary-100 text-primary-800 hover:bg-primary-200 transition-colors"
              >
                {tag.name}
              </a>
            {/each}
          </div>
        {/if}
      </header>

      <!-- Content -->
      <div class="prose prose-lg max-w-none">
        {@html htmlContent}
      </div>

      <!-- Code Snippets -->
      {#if post.code_snippets && post.code_snippets.length > 0}
        <div class="mt-12">
          <h2 class="text-2xl font-bold text-gray-900 mb-6">Interactive Code Examples</h2>
          <div class="space-y-8">
            {#each post.code_snippets as snippet (snippet.id)}
              {#if snippet.is_executable}
                <!-- Executable Code -->
                {#if snippet.execution_type === 'client' && snippet.language === 'javascript'}
                  <ClientExecutor
                    initialCode={snippet.code}
                    editable={snippet.is_editable}
                  />
                {:else if snippet.execution_type === 'server' && snippet.language === 'python'}
                  <ServerExecutor
                    initialCode={snippet.code}
                    editable={snippet.is_editable}
                    snippetId={snippet.id}
                  />
                {/if}
              {:else}
                <!-- Non-executable code display -->
                <div class="card">
                  <div class="flex items-center justify-between mb-4">
                    <span class="text-sm font-medium text-gray-600">
                      {snippet.language.toUpperCase()}
                    </span>
                    <span class="text-xs text-gray-500">
                      Read-only
                    </span>
                  </div>
                  <pre class="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto"><code>{snippet.code}</code></pre>
                </div>
              {/if}
            {/each}
          </div>
        </div>
      {/if}

      <!-- Back Link -->
      <div class="mt-12 pt-8 border-t">
        <a href="/blog" class="text-primary-600 hover:text-primary-700 font-medium">
          ← Back to all posts
        </a>
      </div>
    </article>
  {/if}
</div>
