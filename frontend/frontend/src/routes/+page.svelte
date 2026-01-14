<script lang="ts">
  import { onMount } from 'svelte';
  import { postsService, type PostListItem } from '$lib/services/posts';
  import PostCard from '$lib/components/blog/PostCard.svelte';

  let recentPosts: PostListItem[] = [];
  let loading = true;

  onMount(async () => {
    try {
      const response = await postsService.listPosts({ page: 1, page_size: 3 });
      recentPosts = response.posts;
    } catch (error) {
      console.error('Failed to load recent posts:', error);
    } finally {
      loading = false;
    }
  });
</script>

<svelte:head>
  <title>Home - TechBlog</title>
</svelte:head>

<!-- Hero Section -->
<section class="bg-gradient-to-r from-primary-600 to-primary-800 text-white py-20">
  <div class="container mx-auto px-4 text-center">
    <h1 class="text-5xl font-bold mb-6">Welcome to TechBlog</h1>
    <p class="text-xl mb-8 max-w-2xl mx-auto">
      An interactive technical blog platform where you can read insightful articles
      and execute code snippets directly in your browser.
    </p>
    <div class="flex justify-center space-x-4">
      <a href="/blog" class="btn bg-white text-primary-600 hover:bg-gray-100">
        Browse Posts
      </a>
      <a href="/about" class="btn bg-primary-700 hover:bg-primary-800">
        Learn More
      </a>
    </div>
  </div>
</section>

<!-- Features Section -->
<section class="py-16 bg-white">
  <div class="container mx-auto px-4">
    <h2 class="text-3xl font-bold text-center text-gray-900 mb-12">Features</h2>

    <div class="grid md:grid-cols-3 gap-8">
      <!-- Feature 1 -->
      <div class="text-center">
        <div class="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
          </svg>
        </div>
        <h3 class="text-xl font-semibold mb-2">Technical Articles</h3>
        <p class="text-gray-600">
          Read in-depth tutorials and articles on various programming topics
        </p>
      </div>

      <!-- Feature 2 -->
      <div class="text-center">
        <div class="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
          </svg>
        </div>
        <h3 class="text-xl font-semibold mb-2">Interactive Code</h3>
        <p class="text-gray-600">
          Execute code snippets directly in your browser without any setup
        </p>
      </div>

      <!-- Feature 3 -->
      <div class="text-center">
        <div class="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg class="w-8 h-8 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
          </svg>
        </div>
        <h3 class="text-xl font-semibold mb-2">Secure Execution</h3>
        <p class="text-gray-600">
          Code runs in sandboxed environments with proper security measures
        </p>
      </div>
    </div>
  </div>
</section>

<!-- Recent Posts Section -->
<section class="py-16 bg-gray-50">
  <div class="container mx-auto px-4">
    <div class="flex items-center justify-between mb-8">
      <h2 class="text-3xl font-bold text-gray-900">Recent Posts</h2>
      <a href="/blog" class="text-primary-600 hover:text-primary-700 font-medium">
        View all →
      </a>
    </div>

    {#if loading}
      <div class="flex items-center justify-center py-12">
        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    {:else if recentPosts.length > 0}
      <div class="grid gap-6">
        {#each recentPosts as post (post.id)}
          <PostCard {post} />
        {/each}
      </div>
    {:else}
      <p class="text-center text-gray-600 py-12">No posts yet</p>
    {/if}
  </div>
</section>
