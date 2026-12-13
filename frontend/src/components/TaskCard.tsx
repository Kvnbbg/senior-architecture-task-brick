import React from "react";
import type { Task, TaskStatus, Priority } from "../types/task";

interface TaskCardProps {
  task: Task;
  onStatusChange?: (id: string, status: TaskStatus) => void;
  onPriorityChange?: (id: string, priority: Priority) => void;
}

const statusColors: Record<TaskStatus, string> = {
  todo: "bg-slate-100 text-slate-800",
  in_progress: "bg-blue-100 text-blue-800",
  done: "bg-green-100 text-green-800",
  cancelled: "bg-red-100 text-red-800",
};

const priorityColors: Record<Priority, string> = {
  low: "border-l-4 border-gray-400",
  medium: "border-l-4 border-yellow-400",
  high: "border-l-4 border-orange-500",
  critical: "border-l-4 border-red-600",
};

export const TaskCard: React.FC<TaskCardProps> = ({
  task,
  onStatusChange,
  onPriorityChange,
}) => {
  return (
    <article
      className={`rounded-lg bg-white p-4 shadow-sm ${priorityColors[task.priority]}`}
      data-testid={`task-card-${task.id}`}
    >
      <header className="flex items-start justify-between gap-2">
        <h3 className="text-lg font-semibold text-gray-900">{task.title}</h3>
        <span
          className={`rounded-full px-2 py-0.5 text-xs font-medium ${statusColors[task.status]}`}
        >
          {task.status.replace("_", " ")}
        </span>
      </header>

      {task.description && (
        <p className="mt-2 text-sm text-gray-600">{task.description}</p>
      )}

      <footer className="mt-3 flex items-center justify-between text-xs text-gray-500">
        <span>Priority: {task.priority}</span>
        <time dateTime={task.updatedAt}>
          Updated {new Date(task.updatedAt).toLocaleDateString()}
        </time>
      </footer>
    </article>
  );
};
