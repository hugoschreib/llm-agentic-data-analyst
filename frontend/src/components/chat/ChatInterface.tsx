"use client"

import React, { useState, useRef, useEffect } from 'react';
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Send, Upload, Loader2, Bot, BarChart3, FileSpreadsheet, Sparkles } from "lucide-react";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

import { MarkdownMessage } from "./MarkdownMessage";

interface Message {
  role: 'user' | 'assistant';
  content: string;
  images?: string[];
}

interface ChatInterfaceProps {
  onStatsUpdate: (usage: any, suggestions: string[]) => void;
  suggestionToFill: string | null;
  onSuggestionFilled: () => void;
}

export function ChatInterface({ onStatsUpdate, suggestionToFill, onSuggestionFilled }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [uploadedFilePath, setUploadedFilePath] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState('Thinking...');
  const scrollBottomRef = useRef<HTMLDivElement>(null);
  const [selectedProvider, setSelectedProvider] = useState<string>("MISTRAL");
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (suggestionToFill) {
      setInputValue(suggestionToFill);
      onSuggestionFilled();
    }
  }, [suggestionToFill, onSuggestionFilled]);

  useEffect(() => {
    scrollBottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  useEffect(() => {
    const wsUrl = `ws://localhost:8000/api/ws/chat`;

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log("Connected to WebSocket");
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === 'status') {
        setStatusMessage(data.content);
      } else if (data.type === 'log') {
        if (data.token_usage || data.suggestions) {
          onStatsUpdate(data.token_usage, data.suggestions);
        }
      } else if (data.type === 'result') {
        console.log("Received RESULT:", data);
        if (data.result?.images && data.result.images.length > 0) {
          console.log("Images found:", data.result.images.length);
        } else {
          console.log("No images in result.");
        }
        setIsLoading(false);

        let content = "";

        if (data.final_answer) {
          content += data.final_answer;
        }

        const images = data.result?.images || [];

        onStatsUpdate(data.token_usage, data.suggestions);

        setMessages(prev => [...prev, {
          role: 'assistant',
          content: content || "Analysis complete.",
          images: images
        }]);
      } else if (data.type === 'error') {
        setIsLoading(false);
        setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${data.content}` }]);
      }
    };

    ws.onclose = () => {
      console.log("Disconnected from WebSocket");
    };

    return () => {
      ws.close();
    };
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);

      const formData = new FormData();
      formData.append('file', selectedFile);

      try {
        const res = await fetch('/api/upload', {
          method: 'POST',
          body: formData,
        });

        if (!res.ok) throw new Error('Upload failed');

        const data = await res.json();
        setUploadedFilePath(data.path);
        setMessages(prev => [...prev, { role: 'assistant', content: `File uploaded: ${data.filename}` }]);

        try {
          const suggRes = await fetch('/api/suggestions', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              message: "",
              session_id: "init",
              file_path: data.path,
              provider: selectedProvider
            }),
          });
          if (suggRes.ok) {
            const suggData = await suggRes.json();
            if (suggData.suggestions) {
              onStatsUpdate(null, suggData.suggestions);
            }
          }
        } catch (err) {
          console.error("Failed to fetch suggestions", err);
        }

      } catch (err) {
        console.error("Upload failed", err);
        setMessages(prev => [...prev, { role: 'assistant', content: "Failed to upload file." }]);
      }
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim()) return;

    const userMsg = inputValue;
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setInputValue('');
    setIsLoading(true);
    setStatusMessage('Thinking...');

    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        message: userMsg,
        file_path: uploadedFilePath,
        provider: selectedProvider
      }));
    } else {
      setMessages(prev => [...prev, { role: 'assistant', content: "Connection lost. Please refresh." }]);
      setIsLoading(false);
    }
  };

  return (
    <div className="h-full flex flex-col bg-background">
      <div className="h-16 border-b border-border flex items-center justify-between px-6 bg-card/50 backdrop-blur-sm">
        <h1 className="font-semibold text-lg flex items-center gap-2">
          <Bot className="h-5 w-5 text-primary" />
          LLM Data Analyst
        </h1>
        <Select value={selectedProvider} onValueChange={setSelectedProvider}>
          <SelectTrigger className="w-[180px] bg-background border-input">
            <SelectValue placeholder="Select LLM" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="LMSTUDIO">LM Studio</SelectItem>
            <SelectItem value="OLLAMA">Ollama</SelectItem>
            <SelectItem value="GEMINI">Gemini</SelectItem>
            <SelectItem value="OPENROUTER">OpenRouter</SelectItem>
            <SelectItem value="MISTRAL">Mistral</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="flex-1 overflow-hidden relative">
        <ScrollArea className="h-full p-6 w-full">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center p-8 space-y-8 opacity-0 animate-in fade-in slide-in-from-bottom-4 duration-700">
              <div className="space-y-4">
                <div className="inline-flex items-center justify-center p-4 mb-4 rounded-2xl bg-primary/10 text-primary ring-1 ring-primary/20">
                  <Bot className="w-10 h-10" />
                </div>
                <h1 className="text-4xl font-bold tracking-tight text-foreground sm:text-5xl">
                  Data Insights, <span className="text-primary">Instantly.</span>
                </h1>
                <p className="mx-auto max-w-[600px] text-muted-foreground md:text-xl">
                  Upload your CSV and let our AI agents analyze trends, generate charts, and uncover hidden patterns.
                </p>
              </div>

              <div className="grid gap-6 md:grid-cols-3 w-full max-w-5xl text-left">
                {[
                  { icon: FileSpreadsheet, title: "1. Upload Data", desc: "Connect your CSV file. The system automatically detects schema and data types.", color: "text-primary" },
                  { icon: Sparkles, title: "2. AI Analysis", desc: "Our Agentic Planner creates a strategy, and the Executor runs Python code to find answers.", color: "text-blue-500" },
                  { icon: BarChart3, title: "3. Visualize", desc: "Receive generated charts (Bar, Pie, Line) and professional summaries embedded in the chat.", color: "text-pink-500" }
                ].map((item, i) => (
                  <div key={i} className="group p-6 rounded-xl border border-border bg-card hover:shadow-md transition-all duration-200">
                    <item.icon className={`w-8 h-8 ${item.color} mb-4 group-hover:scale-110 transition-transform`} />
                    <h3 className="font-semibold text-lg mb-2">{item.title}</h3>
                    <p className="text-sm text-muted-foreground">{item.desc}</p>
                  </div>
                ))}
              </div>

              <div className="pt-8">
                <Button
                  size="lg"
                  className="h-12 px-8 text-base shadow-lg shadow-primary/20 hover:shadow-primary/30 transition-all rounded-full"
                  onClick={() => document.getElementById('file-upload')?.click()}
                >
                  <Upload className="h-5 w-5 mr-2" />
                  Start by Uploading CSV
                </Button>
              </div>
            </div>
          ) : (
            <div className="max-w-4xl mx-auto space-y-6 pb-4">
              {messages.map((msg, i) => (
                <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[85%] rounded-2xl px-6 py-4 shadow-sm ${msg.role === 'user'
                    ? 'bg-primary text-white rounded-br-none'
                    : 'bg-card border border-border text-foreground rounded-bl-none'
                    }`}>
                    <MarkdownMessage content={msg.content} role={msg.role} images={msg.images} />
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-muted text-muted-foreground rounded-full px-4 py-2 flex items-center text-sm">
                    <Loader2 className="animate-spin mr-2 h-3 w-3" />
                    <span className="animate-pulse">{statusMessage}</span>
                  </div>
                </div>
              )}
              <div ref={scrollBottomRef} />
            </div>
          )}
        </ScrollArea>
      </div>

      <div className="p-6 border-t border-border bg-background">
        <div className="max-w-4xl mx-auto flex gap-3">
          <Input
            type="file"
            className="hidden"
            id="file-upload"
            onChange={handleFileUpload}
          />
          <Button variant="outline" size="icon" className="h-12 w-12 rounded-xl shrink-0" onClick={() => document.getElementById('file-upload')?.click()}>
            <Upload className="h-5 w-5" />
          </Button>

          <div className="flex-1 relative">
            <Input
              className="h-12 rounded-xl pr-12 text-base bg-muted/50 border-transparent focus:bg-background focus:border-ring transition-all"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
              placeholder={file ? "Ask about your data..." : "Upload a file to start..."}
              disabled={isLoading || (!file && messages.length === 0)}
            />
            <Button
              size="icon"
              className="absolute right-1 top-1 h-10 w-10 rounded-lg"
              onClick={sendMessage}
              disabled={isLoading}
            >
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </div>
        {file && <div className="max-w-4xl mx-auto mt-2 text-xs text-muted-foreground flex items-center gap-2">
          <FileSpreadsheet className="h-3 w-3" />
          Active File: <span className="font-medium text-foreground">{file.name}</span>
        </div>}
      </div>
    </div>
  );
}
