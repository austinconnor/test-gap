import { validateSession } from "../lib/session";

test("loads validator", () => {
  expect(validateSession).toBeDefined();
});

