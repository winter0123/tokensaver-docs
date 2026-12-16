import { describe, expect, test } from "bun:test";
import { Plugin } from "@opencode/plugin/tui";
import tui, { tokensaverModelForm, searchTokensaverModels } from "./tui.js";

describe("OpenCode v2 TUI integration", () => {
  test("loads the v2 TUI SDK and exports a valid plugin definition", () => {
    expect(typeof Plugin.define).toBe("function");
    expect(tui.id).toBe("tokensaver-docs.tui");
    expect(typeof tui.setup).toBe("function");
  });

  test("recognizes only the TokenSaver model selection field", () => {
    const result = tokensaverModelForm({
      title: "Questions",
      fields: [
        {
          type: "string",
          key: "model",
          title: "TokenSaver 모델",
          options: [
            { label: "Claude Sonnet", value: "anthropic/claude-sonnet" },
            { label: "GPT", value: "openai/gpt" },
          ],
        },
        {
          type: "string",
          key: "other",
          title: "Unrelated question",
          options: [{ label: "Other", value: "other" }],
        },
      ],
    });

    expect(result?.fieldKey).toBe("model");
    expect(result?.options.map((option) => option.value)).toEqual([
      "anthropic/claude-sonnet",
      "openai/gpt",
    ]);
    expect(tokensaverModelForm({
      title: "Questions",
      fields: [{ type: "string", key: "other", title: "Other", options: [{ label: "Other" }] }],
    })).toBeNull();
  });

  test("searches the available model options without changing their values", () => {
    const options = [
      { title: "Claude Sonnet", value: "anthropic/claude-sonnet" },
      { title: "GPT", value: "openai/gpt" },
    ];

    expect(searchTokensaverModels(" CLAUDE ", options)).toEqual([options[0]]);
    expect(searchTokensaverModels("", options)).toEqual(options);
  });

  test("registers and releases the form event listener", () => {
    let registeredEvent;
    let listener;
    let disposed = false;

    const cleanup = tui.setup({
      data: {
        on(event, callback) {
          registeredEvent = event;
          listener = callback;
          return () => { disposed = true; };
        },
      },
    });

    expect(registeredEvent).toBe("form.created");
    expect(typeof listener).toBe("function");
    expect(typeof cleanup).toBe("function");
    cleanup();
    expect(disposed).toBe(true);
  });
});
