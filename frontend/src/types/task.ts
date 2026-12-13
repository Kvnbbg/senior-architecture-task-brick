/**
 * Strictly typed Task domain models for the frontend.
 * Mirrors backend contracts — sealed interfaces, no any.
 */
export type TaskStatus = "todo" | "in_progress" | "done" | "cancelled";
export type Priority = "low" | "medium" | "high" | "critical";

export interface Task {
  readonly id: string;
  readonly title: string;
  readonly description: string | null;
  readonly status: TaskStatus;
  readonly priority: Priority;
  readonly createdAt: string;
  readonly updatedAt: string;
  readonly assigneeId: string | null;
}

export interface TaskCreatePayload {
  readonly title: string;
  readonly description?: string;
  readonly priority?: Priority;
  readonly assigneeId?: string;
}
