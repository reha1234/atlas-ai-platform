"use client";

import { Plus, MessageSquare, Trash2 } from "lucide-react";
import type { Conversation } from "@/types";

interface SidebarProps {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
}

export function Sidebar({
  conversations,
  activeId,
  onSelect,
  onNew,
  onDelete,
}: SidebarProps) {
  return (
    <aside className="flex h-full w-72 flex-col border-r border-gray-200 bg-white">
      <div className="flex items-center gap-2 border-b border-gray-200 px-4 py-4">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-atlas-600 text-white">
          <span className="text-sm font-bold">A</span>
        </div>
        <div>
          <h1 className="text-sm font-semibold text-gray-900">Atlas</h1>
          <p className="text-xs text-gray-500">AI Knowledge Platform</p>
        </div>
      </div>

      <div className="p-3">
        <button
          onClick={onNew}
          className="flex w-full items-center gap-2 rounded-lg bg-atlas-600 px-3 py-2.5 text-sm font-medium text-white transition hover:bg-atlas-700 "
        >
          <Plus className="h-4 w-4" />
          New Conversation
        </button>
      </div>

      <div className="chat-scroll flex-1 overflow-y-auto px-2 pb-3">
        {conversations.length === 0 ? (
          <p className="px-3 py-8 text-center text-xs text-gray-400">
            No conversations yet
          </p>
        ) : (
          <ul className="space-y-1">
            {conversations.map((conv) => (
              <li key={conv.id}>
                <div
                  className={`group flex cursor-pointer items-center gap-2 rounded-lg px-3 py-2.5 text-sm transition ${
                    activeId === conv.id
                      ? "bg-atlas-50 text-atlas-700"
                      : "text-gray-700 hover:bg-gray-100"
                  }`}
                  onClick={() => onSelect(conv.id)}
                >
                  <MessageSquare className="h-4 w-4 shrink-0" />
                  <span className="flex-1 truncate">{conv.title}</span>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      onDelete(conv.id);
                    }}
                    title="Delete conversation"
                    className={`shrink-0 rounded-md p-1.5 text-gray-400 transition hover:bg-red-50 hover:text-red-500 ${
                      activeId === conv.id
                        ? "opacity-100"
                        : "opacity-0 group-hover:opacity-100"
                    }`}
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="border-t border-gray-200 px-4 py-3">
        <p className="text-xs text-gray-400">Atlas v1.0.0</p>
      </div>
    </aside>
  );
}
