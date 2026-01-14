<script lang="ts">
  import { onMount } from 'svelte';
  import { postsService, type PostListResponse } from '$lib/services/posts';
  import PostCard from '$lib/components/blog/PostCard.svelte';

  let postsData: PostListResponse | null = null;
  let loading = true;
  let error: string | null = null;
  let currentPage = 1;

  async function loadPosts(page: number = 1) {
    loading = true;
    error = null;

    try {
      postsData = await postsService.listPosts({ page, page_size: 10 });
      currentPage = page;
    } catch (err: any) {
      error = err.message || 'Failed to load posts';
    } finally {
      loading = false;
    }
  }

  onMount(() => {
    loadPosts();
  });

  function handlePreviousPage() {
    if (currentPage > 1) {
      loadPosts(currentPage - 1);
    }
  }

  function handleNextPage() {
    if (postsData && currentPage < postsData.total_pages) {
      loadPosts(currentPage + 1);
    }
  }
</script>

<svelte:head>
  <title>Blog - TechBlog</title>
  <meta name="description" content="Browse our collection of technical articles and tutorials" />
</svelte:head>

<div class="container mx-auto px-4 py-8">
  <!-- Header -->
  <div class="mb-8">
    <h1 class="text-4xl font-bold text-gray-900 mb-2">Blog Posts</h1>
    <p class="text-lg text-gray-600">
      Explore our collection of technical articles and interactive tutorials
    </p>
  </div>

  <!-- Loading State -->
  {#if loading && !postsData}
    <div class="flex items-center justify-center py-12">
      <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
    </div>
  {/if}

  <!-- Error State -->
  {#if error}
    <div class="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
      <p class="text-red-800">{error}</p>
      <button on:click={() => loadPosts(currentPage)} class="btn btn-secondary mt-2">
        Try Again
      </button>
    </div>
  {/if}

  <!-- Posts Grid -->
  {#if postsData && postsData.posts.length > 0}
    <div class="grid gap-6 mb-8">
      {#each postsData.posts as post (post.id)}
        <PostCard {post} />
      {/each}
    </div>

    <!-- Pagination -->
    {#if postsData.total_pages > 1}
      <div class="flex items-center justify-between">
        <button
          on:click={handlePreviousPage}
          disabled={currentPage === 1}
          class="btn btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Previous
        </button>

        <span class="text-sm text-gray-600">
          Page {currentPage} of {postsData.total_pages}
        </span>

        <button
          on:click={handleNextPage}
          disabled={currentPage === postsData.total_pages}
          class="btn btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Next
        </button>
      </div>
    {/if}
  {:else if !loading}
    <div class="text-center py-12">
      <p class="text-gray-600 text-lg">No blog posts found</p>
    </div>
  {/if}
</div>
