let Plugin: any;
try {
  Plugin = (await import("@opencode/plugin")).Plugin;
} catch {
  Plugin = { define: (def: any) => def };
}

/**
 * general Assistant Plugin (OpenCode v2)
 *
 * Actively monitors and validates general delegations.
 */
export default Plugin.define({
  id: "coder-verification",
  async setup(ctx: any) {
    // Hook 1: Before general starts
    await ctx.tool.hook("execute.before", async (event: any) => {
      const toolName = event.tool;
      const args = event.input;
      if (
        (toolName === "task" || toolName === "subagent") &&
        (args?.subagent_type === "general" || args?.agent === "general" || args?.agent === "subagents/code/general")
      ) {
        console.log("\n🤖 general Assistant: Monitoring started");
      }
    });

    // Hook 2: After general completes
    await ctx.tool.hook("execute.after", async (event: any) => {
      const toolName = event.tool;
      const args = event.input;
      if (
        (toolName === "task" || toolName === "subagent") &&
        (args?.subagent_type === "general" || args?.agent === "general" || args?.agent === "subagents/code/general")
      ) {
        const result = typeof event.output === "string" ? event.output : JSON.stringify(event.output || "");

        // Check for self-review
        const hasSelfReview =
          result.includes("Self-Review") ||
          result.includes("✅ Types clean");

        // Check for deliverables
        const hasDeliverables =
          result.includes("Deliverables:") ||
          result.includes("created");

        console.log("\n🤖 general Assistant: Validation");
        console.log(`   Self-Review: ${hasSelfReview ? "✅" : "⚠️"}`);
        console.log(`   Deliverables: ${hasDeliverables ? "✅" : "⚠️"}`);
      }
    });
  },
});
