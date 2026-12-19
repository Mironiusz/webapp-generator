import { describe, expect, it } from "vitest";

import { getRedirectPath } from "../../app/utils/redirectPath";

describe("return address after logging in", () => {
  it.each([
    { name: "the home page", value: "/", path: "/" },
    { name: "a path with a query and a fragment", value: "/notes?page=2&sort=title#top", path: "/notes?page=2&sort=title#top" },
  ])("keeps $name", ({ value, path }) => {
    expect(getRedirectPath(value)).toBe(path);
  });

  it.each([
    { name: "an address without a scheme", value: "//example.com/notes" },
    { name: "an address with a backslash", value: "/\\example.com/notes" },
    { name: "an address with a tab the browser drops", value: "/\t/example.com/notes" },
    { name: "a path that turns into a foreign address", value: "/.//example.com/notes" },
    { name: "a full address", value: "https://example.com/notes" },
    { name: "a script", value: "javascript:alert(1)" },
    { name: "a missing value", value: undefined },
    { name: "an empty value", value: null },
    { name: "a list of values", value: ["/notes", "/"] },
  ])("replaces $name with the home page", ({ value }) => {
    expect(getRedirectPath(value)).toBe("/");
  });
});
