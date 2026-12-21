const assert = require("node:assert/strict");
const test = require("node:test");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const { TaskList, TaskStatus } = require("../.test-dist/TaskList.js");

const sample = {
  id: "task-1",
  title: "Check import",
  description: "Use a sample",
  status: TaskStatus.IN_PROGRESS,
  created_at: "2026-01-01",
  updated_at: "2026-01-01",
};

function show(props) {
  return renderToStaticMarkup(React.createElement(TaskList, props));
}

test("renders a configurable empty state", () => {
  assert.match(show({ tasks: [], emptyMessage: "No assigned tasks" }), /No assigned tasks/);
});

test("shows task content and status without editing controls by default", () => {
  const view = show({ tasks: [sample] });
  assert.match(view, /Check import/);
  assert.match(view, /Use a sample/);
  assert.match(view, /in progress/);
  assert.doesNotMatch(view, /<select/);
});

test("shows a labeled status control when editing is available", () => {
  const view = show({ tasks: [sample], onStatusChange() {} });
  assert.match(view, /aria-label="Change status for Check import"/);
  assert.match(view, /value="in_progress" selected=""/);
});
