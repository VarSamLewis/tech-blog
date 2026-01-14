<script lang="ts">
  import ClientExecutor from '$lib/components/code/ClientExecutor.svelte';
  import ServerExecutor from '$lib/components/code/ServerExecutor.svelte';

  let activeTab: 'javascript' | 'python' = 'javascript';

  const jsExample = `// JavaScript Playground
// Try writing some JavaScript code!

console.log("Hello from JavaScript!");

// Example: Calculate factorial
function factorial(n) {
  if (n <= 1) return 1;
  return n * factorial(n - 1);
}

console.log("Factorial of 5:", factorial(5));

// Example: Array operations
const numbers = [1, 2, 3, 4, 5];
const doubled = numbers.map(n => n * 2);
console.log("Doubled numbers:", doubled);
`;

  const pythonExample = `# Python Playground
# Try writing some Python code!

print("Hello from Python!")

# Example: Calculate factorial
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)

print(f"Factorial of 5: {factorial(5)}")

# Example: List comprehension
numbers = [1, 2, 3, 4, 5]
doubled = [n * 2 for n in numbers]
print(f"Doubled numbers: {doubled}")
`;
</script>

<svelte:head>
  <title>Code Playground - TechBlog</title>
  <meta name="description" content="Try out JavaScript and Python code in your browser" />
</svelte:head>

<div class="container mx-auto px-4 py-8 max-w-6xl">
  <!-- Header -->
  <div class="mb-8">
    <h1 class="text-4xl font-bold text-gray-900 mb-2">Code Playground</h1>
    <p class="text-lg text-gray-600">
      Experiment with JavaScript and Python code right in your browser
    </p>
  </div>

  <!-- Language Tabs -->
  <div class="mb-6">
    <div class="flex space-x-1 bg-gray-100 p-1 rounded-lg inline-flex">
      <button
        on:click={() => (activeTab = 'javascript')}
        class="tab-button"
        class:active={activeTab === 'javascript'}
      >
        <svg class="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 24 24">
          <path d="M0 0h24v24H0V0zm22.034 18.276c-.175-1.095-.888-2.015-3.003-2.873-.736-.345-1.554-.585-1.797-1.14-.091-.33-.105-.51-.046-.705.15-.646.915-.84 1.515-.66.39.12.75.42.976.9 1.034-.676 1.034-.676 1.755-1.125-.27-.42-.404-.601-.586-.78-.63-.705-1.469-1.065-2.834-1.034l-.705.089c-.676.165-1.32.525-1.71 1.005-1.14 1.291-.811 3.541.569 4.471 1.365 1.02 3.361 1.244 3.616 2.205.24 1.17-.87 1.545-1.966 1.41-.811-.18-1.26-.586-1.755-1.336l-1.83 1.051c.21.48.45.689.81 1.109 1.74 1.756 6.09 1.666 6.871-1.004.029-.09.24-.705.074-1.65l.046.067zm-8.983-7.245h-2.248c0 1.938-.009 3.864-.009 5.805 0 1.232.063 2.363-.138 2.711-.33.689-1.18.601-1.566.48-.396-.196-.597-.466-.83-.855-.063-.105-.11-.196-.127-.196l-1.825 1.125c.305.63.75 1.172 1.324 1.517.855.51 2.004.675 3.207.405.783-.226 1.458-.691 1.811-1.411.51-.93.402-2.07.397-3.346.012-2.054 0-4.109 0-6.179l.004-.056z"/>
        </svg>
        JavaScript
      </button>
      <button
        on:click={() => (activeTab = 'python')}
        class="tab-button"
        class:active={activeTab === 'python'}
      >
        <svg class="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 24 24">
          <path d="M14.25.18l.9.2.73.26.59.3.45.32.34.34.25.34.16.33.1.3.04.26.02.2-.01.13V8.5l-.05.63-.13.55-.21.46-.26.38-.3.31-.33.25-.35.19-.35.14-.33.1-.3.07-.26.04-.21.02H8.77l-.69.05-.59.14-.5.22-.41.27-.33.32-.27.35-.2.36-.15.37-.1.35-.07.32-.04.27-.02.21v3.06H3.17l-.21-.03-.28-.07-.32-.12-.35-.18-.36-.26-.36-.36-.35-.46-.32-.59-.28-.73-.21-.88-.14-1.05-.05-1.23.06-1.22.16-1.04.24-.87.32-.71.36-.57.4-.44.42-.33.42-.24.4-.16.36-.1.32-.05.24-.01h.16l.06.01h8.16v-.83H6.18l-.01-2.75-.02-.37.05-.34.11-.31.17-.28.25-.26.31-.23.38-.2.44-.18.51-.15.58-.12.64-.1.71-.06.77-.04.84-.02 1.27.05zm-6.3 1.98l-.23.33-.08.41.08.41.23.34.33.22.41.09.41-.09.33-.22.23-.34.08-.41-.08-.41-.23-.33-.33-.22-.41-.09-.41.09zm13.09 3.95l.28.06.32.12.35.18.36.27.36.35.35.47.32.59.28.73.21.88.14 1.04.05 1.23-.06 1.23-.16 1.04-.24.86-.32.71-.36.57-.4.45-.42.33-.42.24-.4.16-.36.09-.32.05-.24.02-.16-.01h-8.22v.82h5.84l.01 2.76.02.36-.05.34-.11.31-.17.29-.25.25-.31.24-.38.2-.44.17-.51.15-.58.13-.64.09-.71.07-.77.04-.84.01-1.27-.04-1.07-.14-.9-.2-.73-.25-.59-.3-.45-.33-.34-.34-.25-.34-.16-.33-.1-.3-.04-.25-.02-.2.01-.13v-5.34l.05-.64.13-.54.21-.46.26-.38.3-.32.33-.24.35-.2.35-.14.33-.1.3-.06.26-.04.21-.02.13-.01h5.84l.69-.05.59-.14.5-.21.41-.28.33-.32.27-.35.2-.36.15-.36.1-.35.07-.32.04-.28.02-.21V6.07h2.09l.14.01zm-6.47 14.25l-.23.33-.08.41.08.41.23.33.33.23.41.08.41-.08.33-.23.23-.33.08-.41-.08-.41-.23-.33-.33-.23-.41-.08-.41.08z"/>
        </svg>
        Python
      </button>
    </div>
  </div>

  <!-- Info Banner -->
  <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
    <div class="flex items-start space-x-3">
      <svg class="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      <div class="text-sm text-blue-900">
        <p class="font-medium mb-1">Playground Features</p>
        <ul class="list-disc list-inside space-y-1 text-blue-800">
          <li><strong>JavaScript</strong> runs directly in your browser in a sandboxed environment</li>
          <li><strong>Python</strong> runs on our secure servers with rate limits (10/min, 100/hr, 500/day)</li>
          <li>All code is executed in isolated environments for security</li>
        </ul>
      </div>
    </div>
  </div>

  <!-- Code Executor -->
  <div class="bg-white rounded-lg shadow-lg">
    {#if activeTab === 'javascript'}
      <ClientExecutor initialCode={jsExample} editable={true} />
    {:else}
      <ServerExecutor initialCode={pythonExample} editable={true} />
    {/if}
  </div>

  <!-- Tips Section -->
  <div class="mt-8 grid md:grid-cols-2 gap-6">
    <div class="card">
      <h3 class="text-lg font-semibold text-gray-900 mb-3">💡 JavaScript Tips</h3>
      <ul class="space-y-2 text-sm text-gray-600">
        <li>• Use <code class="bg-gray-100 px-1 rounded">console.log()</code> to output values</li>
        <li>• Runs with a 5-second timeout</li>
        <li>• Has access to standard JavaScript features</li>
        <li>• No network access for security</li>
      </ul>
    </div>

    <div class="card">
      <h3 class="text-lg font-semibold text-gray-900 mb-3">🐍 Python Tips</h3>
      <ul class="space-y-2 text-sm text-gray-600">
        <li>• Use <code class="bg-gray-100 px-1 rounded">print()</code> to output values</li>
        <li>• Runs with a 10-second timeout</li>
        <li>• Common libraries available (numpy, pandas, etc.)</li>
        <li>• Rate limits apply for server execution</li>
      </ul>
    </div>
  </div>
</div>

<style>
  .tab-button {
    display: flex;
    align-items: center;
    padding: 0.5rem 1rem;
    border-radius: 0.375rem;
    font-weight: 500;
    color: #6b7280;
    transition: all 0.2s;
    cursor: pointer;
    border: none;
    background: transparent;
  }

  .tab-button:hover {
    color: #374151;
    background: rgba(255, 255, 255, 0.5);
  }

  .tab-button.active {
    color: #0ea5e9;
    background: white;
    box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
  }

  code {
    font-family: 'Courier New', Courier, monospace;
  }
</style>
