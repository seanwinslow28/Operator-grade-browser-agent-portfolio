"use client";

import { useState, useEffect, createContext, useContext } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  LayoutDashboard,
  Bot,
  Settings,
  CheckCircle,
  AlertTriangle,
  Play,
  Pause,
  Square,
  Clock,
  FileText,
  Image,
  Download,
  Eye,
  X,
  Plus,
  Menu,
  ChevronRight,
  Activity,
  Zap,
  Shield,
  Database,
  Moon,
  Sun,
  Filter,
  Search,
  MoreHorizontal,
  ExternalLink,
  RefreshCw,
  AlertCircle,
  PlayCircle,
  PauseCircle,
  StopCircle,
  Calendar,
  User,
  Globe,
  Code,
  Terminal,
  Layers,
  Target,
  TrendingUp
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { Skeleton } from "@/components/ui/skeleton";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";

// Theme Context
interface ThemeContextType {
  theme: 'light' | 'dark';
  toggleTheme: () => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

const ThemeProvider = ({ children }: { children: React.ReactNode }) => {
  const [theme, setTheme] = useState<'light' | 'dark'>('dark');

  const toggleTheme = () => {
    setTheme(prev => prev === 'light' ? 'dark' : 'light');
  };

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark');
  }, [theme]);

  return (
    <ThemeContext.Provider value={{ theme, toggleTheme }}>
      {children}
    </ThemeContext.Provider>
  );
};

// Sidebar Context
interface SidebarContextProps {
  open: boolean;
  setOpen: React.Dispatch<React.SetStateAction<boolean>>;
  animate: boolean;
}

const SidebarContext = createContext<SidebarContextProps | undefined>(undefined);

const useSidebar = () => {
  const context = useContext(SidebarContext);
  if (!context) {
    throw new Error("useSidebar must be used within a SidebarProvider");
  }
  return context;
};

const SidebarProvider = ({
  children,
  open: openProp,
  setOpen: setOpenProp,
  animate = true,
}: {
  children: React.ReactNode;
  open?: boolean;
  setOpen?: React.Dispatch<React.SetStateAction<boolean>>;
  animate?: boolean;
}) => {
  const [openState, setOpenState] = useState(false);

  const open = openProp !== undefined ? openProp : openState;
  const setOpen = setOpenProp !== undefined ? setOpenProp : setOpenState;

  return (
    <SidebarContext.Provider value={{ open, setOpen, animate }}>
      {children}
    </SidebarContext.Provider>
  );
};

const Sidebar = ({
  children,
  open,
  setOpen,
  animate,
}: {
  children: React.ReactNode;
  open?: boolean;
  setOpen?: React.Dispatch<React.SetStateAction<boolean>>;
  animate?: boolean;
}) => {
  return (
    <SidebarProvider open={open} setOpen={setOpen} animate={animate}>
      {children}
    </SidebarProvider>
  );
};

const SidebarBody = (props: React.ComponentProps<typeof motion.div>) => {
  return (
    <>
      <DesktopSidebar {...props} />
      <MobileSidebar {...(props as React.ComponentProps<"div">)} />
    </>
  );
};

const DesktopSidebar = ({
  className,
  children,
  ...props
}: React.ComponentProps<typeof motion.div>) => {
  const { open, setOpen, animate } = useSidebar();
  return (
    <motion.div
      className={cn(
        "h-full px-4 py-4 hidden md:flex md:flex-col bg-background border-r border-border w-[280px] flex-shrink-0",
        className
      )}
      animate={{
        width: animate ? (open ? "280px" : "60px") : "280px",
      }}
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
      {...props}
    >
      {children}
    </motion.div>
  );
};

const MobileSidebar = ({
  className,
  children,
  ...props
}: React.ComponentProps<"div">) => {
  const { open, setOpen } = useSidebar();
  return (
    <>
      <div
        className={cn(
          "h-16 px-4 py-4 flex flex-row md:hidden items-center justify-between bg-background border-b border-border w-full"
        )}
        {...props}
      >
        <div className="flex justify-end z-20 w-full">
          <Menu
            className="text-foreground cursor-pointer"
            onClick={() => setOpen(!open)}
          />
        </div>
        <AnimatePresence>
          {open && (
            <motion.div
              initial={{ x: "-100%", opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              exit={{ x: "-100%", opacity: 0 }}
              transition={{
                duration: 0.3,
                ease: "easeInOut",
              }}
              className={cn(
                "fixed h-full w-full inset-0 bg-background p-10 z-[100] flex flex-col justify-between",
                className
              )}
            >
              <div
                className="absolute right-10 top-10 z-50 text-foreground cursor-pointer"
                onClick={() => setOpen(!open)}
              >
                <X />
              </div>
              {children}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </>
  );
};

interface Links {
  label: string;
  href: string;
  icon: React.JSX.Element | React.ReactNode;
}

const SidebarLink = ({
  link,
  className,
  onClick,
  ...props
}: {
  link: Links;
  className?: string;
  onClick?: () => void;
  props?: any;
}) => {
  const { open, animate } = useSidebar();
  return (
    <div
      onClick={onClick}
      className={cn(
        "flex items-center justify-start gap-2 group/sidebar py-2 cursor-pointer",
        className
      )}
      {...props}
    >
      {link.icon}
      <motion.span
        animate={{
          display: animate ? (open ? "inline-block" : "none") : "inline-block",
          opacity: animate ? (open ? 1 : 0) : 1,
        }}
        className="text-foreground text-sm group-hover/sidebar:translate-x-1 transition duration-150 whitespace-pre inline-block !p-0 !m-0"
      >
        {link.label}
      </motion.span>
    </div>
  );
};

// Theme Toggle Component
const ThemeToggle = () => {
  const { theme, toggleTheme } = useTheme();

  return (
    <motion.button
      onClick={toggleTheme}
      className="relative flex h-8 w-16 cursor-pointer items-center rounded-full p-1 transition-colors shadow-sm border duration-300 bg-muted"
      whileTap={{ scale: 0.95 }}
      aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
    >
      <span className="sr-only">Toggle color mode</span>
      <span className="absolute left-2 z-10 text-foreground opacity-0 transition-opacity duration-200 ease-in-out dark:opacity-100">
        <Moon className="size-4" />
      </span>
      <span className="absolute right-2 z-10 text-foreground opacity-100 transition-opacity duration-200 ease-in-out dark:opacity-0">
        <Sun className="size-4" />
      </span>
      <motion.div
        className="absolute z-20 flex h-6 w-6 items-center justify-center rounded-full bg-primary shadow-md"
        initial={false}
        animate={{
          x: theme === 'dark' ? 32 : 2,
          rotate: theme === 'dark' ? 40 : 0,
        }}
        transition={{
          type: 'spring',
          stiffness: 300,
          damping: 50,
          duration: 0.2,
        }}
      >
        <motion.div
          initial={false}
          animate={{
            rotate: theme === 'dark' ? 0 : 180,
            opacity: [1, 0, 1],
            scale: [1, 0.8, 1],
          }}
          transition={{
            duration: 0.4,
            opacity: { duration: 0.2 },
          }}
        >
          <Sun size={16} className="text-primary-foreground" />
        </motion.div>
      </motion.div>
    </motion.button>
  );
};

// Mock Data
const mockRuns = [
  {
    id: "run-001",
    name: "E-commerce Data Scraping",
    status: "running" as const,
    startTime: new Date(Date.now() - 3600000),
    duration: "1h 23m",
    progress: 65,
    artifacts: 12,
    objective: "Scrape product data from top 10 e-commerce sites"
  },
  {
    id: "run-002",
    name: "Social Media Analysis",
    status: "completed" as const,
    startTime: new Date(Date.now() - 7200000),
    duration: "2h 15m",
    progress: 100,
    artifacts: 8,
    objective: "Analyze sentiment from social media posts"
  },
  {
    id: "run-003",
    name: "Form Automation Test",
    status: "failed" as const,
    startTime: new Date(Date.now() - 1800000),
    duration: "30m",
    progress: 25,
    artifacts: 3,
    objective: "Automate form filling across multiple sites"
  },
  {
    id: "run-004",
    name: "API Integration",
    status: "pending" as const,
    startTime: new Date(),
    duration: "0m",
    progress: 0,
    artifacts: 0,
    objective: "Integrate with external APIs for data collection"
  }
];

const mockActions = [
  {
    id: "action-001",
    timestamp: new Date(Date.now() - 300000),
    type: "navigation",
    description: "Navigated to https://example.com/products",
    status: "completed" as const,
    screenshot: "/api/placeholder/400/300"
  },
  {
    id: "action-002",
    timestamp: new Date(Date.now() - 240000),
    type: "click",
    description: "Clicked on 'Load More Products' button",
    status: "completed" as const,
    screenshot: "/api/placeholder/400/300"
  },
  {
    id: "action-003",
    timestamp: new Date(Date.now() - 180000),
    type: "extraction",
    description: "Extracted product data from page",
    status: "completed" as const,
    data: { products: 24, categories: 5 }
  },
  {
    id: "action-004",
    timestamp: new Date(Date.now() - 120000),
    type: "form_fill",
    description: "Attempting to fill search form",
    status: "pending_approval" as const,
    requiresApproval: true
  }
];

const mockArtifacts = [
  {
    id: "artifact-001",
    name: "product_data.json",
    type: "data",
    size: "2.4 MB",
    createdAt: new Date(Date.now() - 1800000),
    runId: "run-001"
  },
  {
    id: "artifact-002",
    name: "screenshot_001.png",
    type: "image",
    size: "1.2 MB",
    createdAt: new Date(Date.now() - 1200000),
    runId: "run-001"
  },
  {
    id: "artifact-003",
    name: "error_log.txt",
    type: "log",
    size: "45 KB",
    createdAt: new Date(Date.now() - 600000),
    runId: "run-003"
  }
];

const mockApprovals = [
  {
    id: "approval-001",
    action: "Fill payment form",
    description: "Agent wants to fill payment information on checkout page",
    risk: "high" as const,
    timestamp: new Date(Date.now() - 300000),
    details: {
      url: "https://shop.example.com/checkout",
      formFields: ["credit_card", "billing_address"],
      estimatedCost: "$0.00"
    }
  },
  {
    id: "approval-002",
    action: "Delete cached data",
    description: "Agent wants to clear browser cache and cookies",
    risk: "medium" as const,
    timestamp: new Date(Date.now() - 600000),
    details: {
      dataTypes: ["cookies", "localStorage", "cache"],
      size: "15.2 MB"
    }
  }
];

// Main App Component
const AgentControllerApp = () => {
  const [currentView, setCurrentView] = useState("dashboard");
  const [selectedRun, setSelectedRun] = useState<string | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const sidebarLinks = [
    {
      label: "Dashboard",
      href: "#",
      icon: <LayoutDashboard className="text-foreground h-5 w-5 flex-shrink-0" />,
    },
    {
      label: "Agent Runs",
      href: "#",
      icon: <Bot className="text-foreground h-5 w-5 flex-shrink-0" />,
    },
    {
      label: "Approvals",
      href: "#",
      icon: <Shield className="text-foreground h-5 w-5 flex-shrink-0" />,
    },
    {
      label: "Artifacts",
      href: "#",
      icon: <Database className="text-foreground h-5 w-5 flex-shrink-0" />,
    },
    {
      label: "Settings",
      href: "#",
      icon: <Settings className="text-foreground h-5 w-5 flex-shrink-0" />,
    },
  ];

  const handleNavigation = (view: string) => {
    setIsLoading(true);
    setTimeout(() => {
      setCurrentView(view);
      setIsLoading(false);
    }, 300);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "running": return "bg-blue-500";
      case "completed": return "bg-green-500";
      case "failed": return "bg-red-500";
      case "pending": return "bg-yellow-500";
      default: return "bg-gray-500";
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "running": return <PlayCircle className="h-4 w-4" />;
      case "completed": return <CheckCircle className="h-4 w-4" />;
      case "failed": return <AlertCircle className="h-4 w-4" />;
      case "pending": return <Clock className="h-4 w-4" />;
      default: return <Clock className="h-4 w-4" />;
    }
  };

  const DashboardView = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground">Monitor your agent activities and performance</p>
        </div>
        <Dialog>
          <DialogTrigger asChild>
            <Button className="gap-2">
              <Plus className="h-4 w-4" />
              Create New Run
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Create New Agent Run</DialogTitle>
              <DialogDescription>
                Define the objective and configuration for your new agent run.
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium">Run Name</label>
                <Input placeholder="Enter run name..." />
              </div>
              <div>
                <label className="text-sm font-medium">Objective</label>
                <Textarea placeholder="Describe what the agent should accomplish..." />
              </div>
              <div className="flex justify-end gap-2">
                <Button variant="outline">Cancel</Button>
                <Button>Create Run</Button>
              </div>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Runs</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">2</div>
            <p className="text-xs text-muted-foreground">+1 from last hour</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Completed Today</CardTitle>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">8</div>
            <p className="text-xs text-muted-foreground">+12% from yesterday</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pending Approvals</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">3</div>
            <p className="text-xs text-muted-foreground">Requires attention</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">94%</div>
            <p className="text-xs text-muted-foreground">+2% from last week</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Recent Runs</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mockRuns.slice(0, 3).map((run) => (
                <div key={run.id} className="flex items-center space-x-4">
                  <div className={`w-2 h-2 rounded-full ${getStatusColor(run.status)}`} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">{run.name}</p>
                    <p className="text-xs text-muted-foreground">{run.duration}</p>
                  </div>
                  <Badge variant={run.status === 'completed' ? 'default' : 'secondary'}>
                    {run.status}
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>System Status</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm">Browser Engine</span>
                <Badge variant="default">Online</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">AI Model</span>
                <Badge variant="default">Connected</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Proxy Network</span>
                <Badge variant="secondary">Limited</Badge>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Storage</span>
                <Badge variant="default">85% Available</Badge>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );

  const RunsListView = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Agent Runs</h1>
          <p className="text-muted-foreground">Manage and monitor your agent executions</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            <Filter className="h-4 w-4 mr-2" />
            Filter
          </Button>
          <Button size="sm">
            <Plus className="h-4 w-4 mr-2" />
            New Run
          </Button>
        </div>
      </div>

      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Name</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Start Time</TableHead>
                <TableHead>Duration</TableHead>
                <TableHead>Progress</TableHead>
                <TableHead>Artifacts</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {mockRuns.map((run) => (
                <TableRow key={run.id} className="cursor-pointer hover:bg-muted/50">
                  <TableCell>
                    <div>
                      <div className="font-medium">{run.name}</div>
                      <div className="text-sm text-muted-foreground truncate max-w-xs">
                        {run.objective}
                      </div>
                    </div>
                  </TableCell>
                  <TableCell>
                    <Badge variant={run.status === 'completed' ? 'default' : 'secondary'} className="gap-1">
                      {getStatusIcon(run.status)}
                      {run.status}
                    </Badge>
                  </TableCell>
                  <TableCell>{run.startTime.toLocaleString()}</TableCell>
                  <TableCell>{run.duration}</TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      <Progress value={run.progress} className="w-16" />
                      <span className="text-sm">{run.progress}%</span>
                    </div>
                  </TableCell>
                  <TableCell>{run.artifacts}</TableCell>
                  <TableCell>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => {
                        setSelectedRun(run.id);
                        handleNavigation('run-detail');
                      }}
                    >
                      <ExternalLink className="h-4 w-4" />
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );

  const RunDetailView = () => {
    const run = mockRuns.find(r => r.id === selectedRun);
    if (!run) return <div>Run not found</div>;

    return (
      <div className="space-y-6">
        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => handleNavigation('runs')}
          >
            ← Back to Runs
          </Button>
          <ChevronRight className="h-4 w-4 text-muted-foreground" />
          <span className="font-medium">{run.name}</span>
        </div>

        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">{run.name}</h1>
            <p className="text-muted-foreground">{run.objective}</p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm">
              <PauseCircle className="h-4 w-4 mr-2" />
              Pause
            </Button>
            <Button variant="outline" size="sm">
              <StopCircle className="h-4 w-4 mr-2" />
              Stop
            </Button>
            <Button size="sm">
              <RefreshCw className="h-4 w-4 mr-2" />
              Restart
            </Button>
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Status</CardTitle>
            </CardHeader>
            <CardContent>
              <Badge variant={run.status === 'completed' ? 'default' : 'secondary'} className="gap-1">
                {getStatusIcon(run.status)}
                {run.status}
              </Badge>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Duration</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{run.duration}</div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Progress</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-2">
                <Progress value={run.progress} className="flex-1" />
                <span className="text-sm font-medium">{run.progress}%</span>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Artifacts</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{run.artifacts}</div>
            </CardContent>
          </Card>
        </div>

        <Tabs defaultValue="actions" className="space-y-4">
          <TabsList>
            <TabsTrigger value="plan">Plan</TabsTrigger>
            <TabsTrigger value="actions">Live Actions</TabsTrigger>
            <TabsTrigger value="artifacts">Artifacts</TabsTrigger>
            <TabsTrigger value="logs">Logs</TabsTrigger>
          </TabsList>

          <TabsContent value="plan" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Execution Plan</CardTitle>
                <CardDescription>
                  The agent's planned approach to accomplish the objective
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-start gap-3">
                    <div className="w-6 h-6 rounded-full bg-primary text-primary-foreground flex items-center justify-center text-xs font-medium">1</div>
                    <div>
                      <div className="font-medium">Navigate to target websites</div>
                      <div className="text-sm text-muted-foreground">Access the list of e-commerce sites</div>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <div className="w-6 h-6 rounded-full bg-primary text-primary-foreground flex items-center justify-center text-xs font-medium">2</div>
                    <div>
                      <div className="font-medium">Extract product data</div>
                      <div className="text-sm text-muted-foreground">Scrape product names, prices, and descriptions</div>
                    </div>
                  </div>
                  <div className="flex items-start gap-3">
                    <div className="w-6 h-6 rounded-full bg-muted text-muted-foreground flex items-center justify-center text-xs font-medium">3</div>
                    <div>
                      <div className="font-medium">Process and validate data</div>
                      <div className="text-sm text-muted-foreground">Clean and structure the extracted information</div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="actions" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Live Action Stream</CardTitle>
                <CardDescription>
                  Real-time view of agent actions and decisions
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ScrollArea className="h-96">
                  <div className="space-y-4">
                    {mockActions.map((action) => (
                      <motion.div
                        key={action.id}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="flex items-start gap-3 p-3 rounded-lg border"
                      >
                        <div className="w-2 h-2 rounded-full bg-blue-500 mt-2" />
                        <div className="flex-1">
                          <div className="flex items-center justify-between">
                            <div className="font-medium">{action.description}</div>
                            <div className="text-xs text-muted-foreground">
                              {action.timestamp.toLocaleTimeString()}
                            </div>
                          </div>
                          <div className="flex items-center gap-2 mt-1">
                            <Badge variant="outline" className="text-xs">
                              {action.type}
                            </Badge>
                            {action.status === 'pending_approval' && (
                              <Badge variant="destructive" className="text-xs">
                                Needs Approval
                              </Badge>
                            )}
                          </div>
                          {action.screenshot && (
                            <div className="mt-2">
                              <img
                                src={action.screenshot}
                                alt="Screenshot"
                                className="w-32 h-20 object-cover rounded border"
                              />
                            </div>
                          )}
                        </div>
                      </motion.div>
                    ))}
                  </div>
                </ScrollArea>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="artifacts" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Generated Artifacts</CardTitle>
                <CardDescription>
                  Files, screenshots, and data generated during execution
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                  {mockArtifacts.filter(a => a.runId === selectedRun).map((artifact) => (
                    <Card key={artifact.id}>
                      <CardContent className="p-4">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 rounded-lg bg-muted flex items-center justify-center">
                            {artifact.type === 'image' ? <Image className="h-5 w-5" /> :
                             artifact.type === 'data' ? <Database className="h-5 w-5" /> :
                             <FileText className="h-5 w-5" />}
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="font-medium truncate">{artifact.name}</div>
                            <div className="text-sm text-muted-foreground">{artifact.size}</div>
                          </div>
                          <Button variant="ghost" size="sm">
                            <Download className="h-4 w-4" />
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="logs" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Execution Logs</CardTitle>
                <CardDescription>
                  Detailed logs and debug information
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="bg-muted rounded-lg p-4 font-mono text-sm">
                  <div className="space-y-1">
                    <div className="text-green-600">[INFO] Starting agent execution...</div>
                    <div className="text-blue-600">[DEBUG] Loading browser engine</div>
                    <div className="text-green-600">[INFO] Navigation to https://example.com successful</div>
                    <div className="text-yellow-600">[WARN] Rate limiting detected, implementing delay</div>
                    <div className="text-green-600">[INFO] Data extraction completed: 24 products</div>
                    <div className="text-red-600">[ERROR] Failed to access restricted area</div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    );
  };

  const ApprovalsView = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Approval Queue</h1>
          <p className="text-muted-foreground">Review and approve sensitive agent actions</p>
        </div>
        <Badge variant="destructive" className="gap-1">
          <AlertTriangle className="h-3 w-3" />
          {mockApprovals.length} Pending
        </Badge>
      </div>

      <div className="space-y-4">
        {mockApprovals.map((approval) => (
          <Card key={approval.id}>
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <Badge variant={approval.risk === 'high' ? 'destructive' : 'secondary'}>
                      {approval.risk} risk
                    </Badge>
                    <span className="text-sm text-muted-foreground">
                      {approval.timestamp.toLocaleString()}
                    </span>
                  </div>
                  <div>
                    <h3 className="font-semibold text-lg">{approval.action}</h3>
                    <p className="text-muted-foreground">{approval.description}</p>
                  </div>
                  <div className="space-y-2">
                    <div className="text-sm font-medium">Details:</div>
                    <div className="bg-muted rounded-lg p-3 text-sm">
                      {Object.entries(approval.details).map(([key, value]) => (
                        <div key={key} className="flex justify-between">
                          <span className="capitalize">{key.replace('_', ' ')}:</span>
                          <span>{Array.isArray(value) ? value.join(', ') : value}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button variant="outline" size="sm">
                    <X className="h-4 w-4 mr-2" />
                    Reject
                  </Button>
                  <Button size="sm">
                    <CheckCircle className="h-4 w-4 mr-2" />
                    Approve
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );

  const ArtifactsView = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Artifacts Library</h1>
          <p className="text-muted-foreground">Browse and manage generated files and data</p>
        </div>
        <div className="flex gap-2">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input placeholder="Search artifacts..." className="pl-10 w-64" />
          </div>
          <Button variant="outline" size="sm">
            <Filter className="h-4 w-4 mr-2" />
            Filter
          </Button>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {mockArtifacts.map((artifact) => (
          <Card key={artifact.id} className="hover:shadow-md transition-shadow">
            <CardContent className="p-4">
              <div className="flex items-start justify-between mb-3">
                <div className="w-12 h-12 rounded-lg bg-muted flex items-center justify-center">
                  {artifact.type === 'image' ? <Image className="h-6 w-6" /> :
                   artifact.type === 'data' ? <Database className="h-6 w-6" /> :
                   <FileText className="h-6 w-6" />}
                </div>
                <Button variant="ghost" size="sm">
                  <MoreHorizontal className="h-4 w-4" />
                </Button>
              </div>
              <div className="space-y-2">
                <div className="font-medium truncate">{artifact.name}</div>
                <div className="text-sm text-muted-foreground">{artifact.size}</div>
                <div className="text-xs text-muted-foreground">
                  {artifact.createdAt.toLocaleString()}
                </div>
                <Badge variant="outline" className="text-xs">
                  {artifact.runId}
                </Badge>
              </div>
              <div className="flex gap-2 mt-4">
                <Button variant="outline" size="sm" className="flex-1">
                  <Eye className="h-4 w-4 mr-2" />
                  View
                </Button>
                <Button variant="outline" size="sm" className="flex-1">
                  <Download className="h-4 w-4 mr-2" />
                  Download
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );

  const SettingsView = () => (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
        <p className="text-muted-foreground">Configure tools, models, and preferences</p>
      </div>

      <Tabs defaultValue="tools" className="space-y-4">
        <TabsList>
          <TabsTrigger value="tools">Tools</TabsTrigger>
          <TabsTrigger value="models">AI Models</TabsTrigger>
          <TabsTrigger value="security">Security</TabsTrigger>
          <TabsTrigger value="general">General</TabsTrigger>
        </TabsList>

        <TabsContent value="tools" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Available Tools</CardTitle>
              <CardDescription>
                Configure which tools the agent can use
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">Browser Automation</div>
                  <div className="text-sm text-muted-foreground">Navigate and interact with web pages</div>
                </div>
                <Switch defaultChecked />
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">Form Filling</div>
                  <div className="text-sm text-muted-foreground">Automatically fill out forms</div>
                </div>
                <Switch defaultChecked />
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">File Downloads</div>
                  <div className="text-sm text-muted-foreground">Download files and documents</div>
                </div>
                <Switch />
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">API Integrations</div>
                  <div className="text-sm text-muted-foreground">Connect to external APIs</div>
                </div>
                <Switch defaultChecked />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="models" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>AI Model Configuration</CardTitle>
              <CardDescription>
                Configure the AI models used for decision making
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium">Primary Model</label>
                <Input defaultValue="gpt-4-turbo" />
              </div>
              <div>
                <label className="text-sm font-medium">API Key</label>
                <Input type="password" placeholder="sk-..." />
              </div>
              <div>
                <label className="text-sm font-medium">Temperature</label>
                <Input type="number" defaultValue="0.7" min="0" max="1" step="0.1" />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="security" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Security Settings</CardTitle>
              <CardDescription>
                Configure security and approval requirements
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">Require approval for payments</div>
                  <div className="text-sm text-muted-foreground">Always ask before processing payments</div>
                </div>
                <Switch defaultChecked />
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">Require approval for data deletion</div>
                  <div className="text-sm text-muted-foreground">Ask before deleting any data</div>
                </div>
                <Switch defaultChecked />
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">Enable audit logging</div>
                  <div className="text-sm text-muted-foreground">Log all agent actions for review</div>
                </div>
                <Switch defaultChecked />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="general" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>General Preferences</CardTitle>
              <CardDescription>
                Configure general application settings
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium">Default timeout (seconds)</label>
                <Input type="number" defaultValue="30" />
              </div>
              <div>
                <label className="text-sm font-medium">Max concurrent runs</label>
                <Input type="number" defaultValue="3" />
              </div>
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">Auto-save artifacts</div>
                  <div className="text-sm text-muted-foreground">Automatically save generated files</div>
                </div>
                <Switch defaultChecked />
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );

  const renderCurrentView = () => {
    if (isLoading) {
      return (
        <div className="space-y-6">
          <div className="space-y-2">
            <Skeleton className="h-8 w-64" />
            <Skeleton className="h-4 w-96" />
          </div>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            {Array.from({ length: 4 }).map((_, i) => (
              <Card key={i}>
                <CardContent className="p-6">
                  <Skeleton className="h-20 w-full" />
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      );
    }

    switch (currentView) {
      case "dashboard": return <DashboardView />;
      case "runs": return <RunsListView />;
      case "run-detail": return <RunDetailView />;
      case "approvals": return <ApprovalsView />;
      case "artifacts": return <ArtifactsView />;
      case "settings": return <SettingsView />;
      default: return <DashboardView />;
    }
  };

  return (
    <div className="flex h-screen bg-background">
      <Sidebar open={sidebarOpen} setOpen={setSidebarOpen}>
        <SidebarBody className="justify-between gap-10">
          <div className="flex flex-col flex-1 overflow-y-auto overflow-x-hidden">
            <div className="flex items-center gap-2 mb-8">
              <div className="h-8 w-8 bg-primary rounded-lg flex items-center justify-center">
                <Bot className="h-5 w-5 text-primary-foreground" />
              </div>
              <motion.span
                animate={{
                  display: sidebarOpen ? "inline-block" : "none",
                  opacity: sidebarOpen ? 1 : 0,
                }}
                className="font-bold text-lg whitespace-pre"
              >
                AgentControl
              </motion.span>
            </div>
            <div className="flex flex-col gap-2">
              {sidebarLinks.map((link, idx) => (
                <SidebarLink
                  key={idx}
                  link={link}
                  onClick={() => {
                    const viewMap: Record<string, string> = {
                      "Dashboard": "dashboard",
                      "Agent Runs": "runs",
                      "Approvals": "approvals",
                      "Artifacts": "artifacts",
                      "Settings": "settings"
                    };
                    handleNavigation(viewMap[link.label] || "dashboard");
                  }}
                />
              ))}
            </div>
          </div>
        </SidebarBody>
      </Sidebar>

      <div className="flex-1 flex flex-col overflow-hidden">
        <header className="h-16 border-b border-border flex items-center justify-between px-6">
          <div className="flex items-center gap-4">
            <Button
              variant="ghost"
              size="sm"
              className="md:hidden"
              onClick={() => setSidebarOpen(!sidebarOpen)}
            >
              <Menu className="h-5 w-5" />
            </Button>
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Calendar className="h-4 w-4" />
              {new Date().toLocaleDateString()}
            </div>
          </div>
          <div className="flex items-center gap-4">
            <ThemeToggle />
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 bg-green-500 rounded-full" />
              <span className="text-sm text-muted-foreground">System Online</span>
            </div>
          </div>
        </header>

        <main className="flex-1 overflow-auto p-6">
          <motion.div
            key={currentView}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            {renderCurrentView()}
          </motion.div>
        </main>
      </div>
    </div>
  );
};

const AgentControllerDemo = () => {
  return (
    <ThemeProvider>
      <div className="min-h-screen bg-background text-foreground">
        <AgentControllerApp />
      </div>
    </ThemeProvider>
  );
};

export default AgentControllerDemo;
