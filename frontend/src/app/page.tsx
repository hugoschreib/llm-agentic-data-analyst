"use client"

import { useState } from "react";
import { ChatInterface } from "@/components/chat/ChatInterface";
import { Sidebar } from "@/components/layout/Sidebar";

export default function Home() {
  const [tokenUsage, setTokenUsage] = useState<{ input: number; output: number } | null>(null);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [selectedSuggestion, setSelectedSuggestion] = useState<string | null>(null);

  const handleUpdateStats = (usage: any, newSuggestions: string[]) => {
    if (usage) {
      setTokenUsage(prev => {
        if (!prev) return usage;
        return {
          input: prev.input + (usage.input || 0),
          output: prev.output + (usage.output || 0)
        };
      });
    }
    if (newSuggestions) setSuggestions(newSuggestions);
  };

  return (
    <main className="flex h-screen w-full bg-background overflow-hidden">
      <Sidebar 
        tokenUsage={tokenUsage} 
        suggestions={suggestions} 
        onSuggestionClick={setSelectedSuggestion}
      />
      <div className="flex-1 h-full">
         <ChatInterface 
           onStatsUpdate={handleUpdateStats} 
           suggestionToFill={selectedSuggestion}
           onSuggestionFilled={() => setSelectedSuggestion(null)}
         />
      </div>
    </main>
  );
}