"use client"

import { Lightbulb, Coins, Download } from "lucide-react";
import { Button } from "@/components/ui/button";

interface SidebarProps {
  tokenUsage: { input: number; output: number } | null;
  suggestions: string[];
  onSuggestionClick: (suggestion: string) => void;
}

export function Sidebar({ tokenUsage, suggestions, onSuggestionClick }: SidebarProps) {
  const totalCost = tokenUsage
    ? ((tokenUsage.input / 1000) * 0.0015 + (tokenUsage.output / 1000) * 0.002).toFixed(4)
    : "0.0000";

  const handleDownloadCosts = () => {
    window.open('/api/costs', '_blank');
  };

  return (
    <div className="w-80 h-full border-r border-sidebar-border bg-sidebar flex flex-col">
      <div className="p-4 border-b border-sidebar-border">
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-sm font-semibold flex items-center gap-2 text-sidebar-foreground">
            <Coins className="h-4 w-4" />
            Token Usage
          </h2>
          <Button variant="ghost" size="icon" className="h-6 w-6" onClick={handleDownloadCosts}>
            <Download className="h-3 w-3" />
          </Button>
        </div>
        <div className="text-2xl font-bold text-sidebar-foreground">${totalCost}</div>
        <p className="text-xs text-muted-foreground mb-4">Estimated Cost</p>
        <div className="space-y-2 text-sm text-sidebar-foreground">
          <div className="flex justify-between">
            <span className="text-muted-foreground">Input:</span>
            <span>{tokenUsage?.input || 0}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-muted-foreground">Output:</span>
            <span>{tokenUsage?.output || 0}</span>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-hidden flex flex-col p-4">
        <h2 className="text-sm font-semibold flex items-center gap-2 mb-3 text-sidebar-foreground">
          <Lightbulb className="h-4 w-4" />
          Suggestions
        </h2>
        <div className="flex-1 overflow-y-auto pr-1">
          {suggestions.length > 0 ? (
            <div className="flex flex-col gap-2">
              {suggestions.map((suggestion, idx) => (
                <button
                  key={idx}
                  className="text-left p-3 rounded-md border border-sidebar-border bg-sidebar-accent/50 hover:bg-sidebar-accent hover:text-sidebar-accent-foreground transition-colors text-sm"
                  onClick={() => onSuggestionClick(suggestion)}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          ) : (
            <div className="text-sm text-muted-foreground text-center mt-4">
              Upload data to receive analysis suggestions.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
