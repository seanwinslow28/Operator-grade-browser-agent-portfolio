"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle } from "@/components/ui/alert-dialog"
import { motion } from "framer-motion"
import { fadeInUp, staggerContainer } from "@/lib/motion"
import { CheckCircle, XCircle, Clock, DollarSign } from "lucide-react"
import { api, Approval } from "@/lib/api"

export default function ApprovalsPage() {
  const [approvals, setApprovals] = useState<Approval[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedApproval, setSelectedApproval] = useState<Approval | null>(null)
  const [dialogOpen, setDialogOpen] = useState(false)
  const [dialogAction, setDialogAction] = useState<"approve" | "reject">("approve")

  const fetchApprovals = async () => {
    try {
      const data = await api.getApprovals()
      setApprovals(data)
    } catch (error) {
      console.error("Failed to fetch approvals:", error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchApprovals()
  }, [])

  const handleAction = async () => {
    if (!selectedApproval) return

    try {
      if (dialogAction === "approve") {
        await api.approveRequest(selectedApproval.id)
      } else {
        await api.rejectRequest(selectedApproval.id, "Rejected via UI")
      }

      // Optimistically update the list
      setApprovals(prev => prev.map(a =>
        a.id === selectedApproval.id
          ? { ...a, status: dialogAction === "approve" ? "approved" : "rejected" as const }
          : a
      ))

      setDialogOpen(false)
      setSelectedApproval(null)
    } catch (error) {
      console.error(`Failed to ${dialogAction} approval:`, error)
      alert(`Failed to ${dialogAction} request`)
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "pending":
        return <Badge variant="outline" className="gap-1"><Clock className="h-3 w-3" /> Pending</Badge>
      case "approved":
        return <Badge variant="default" className="gap-1"><CheckCircle className="h-3 w-3" /> Approved</Badge>
      case "rejected":
        return <Badge variant="destructive" className="gap-1"><XCircle className="h-3 w-3" /> Rejected</Badge>
      default:
        return <Badge variant="secondary">{status}</Badge>
    }
  }

  return (
    <motion.div
      variants={staggerContainer}
      initial="initial"
      animate="animate"
      className="space-y-6"
    >
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Approvals</h2>
        <p className="text-muted-foreground">
          Review and manage browser action approval requests
        </p>
      </div>

      <div className="grid gap-4">
        {loading ? (
          <Card>
            <CardContent className="p-6">
              <p className="text-center text-muted-foreground">Loading approvals...</p>
            </CardContent>
          </Card>
        ) : approvals.length === 0 ? (
          <Card>
            <CardContent className="p-6">
              <p className="text-center text-muted-foreground">No approval requests found</p>
            </CardContent>
          </Card>
        ) : (
          approvals.map((approval, index) => (
            <motion.div
              key={approval.id}
              variants={fadeInUp}
              transition={{ delay: index * 0.05 }}
            >
              <Card>
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div className="space-y-1">
                      <CardTitle className="text-lg">
                        {approval.description || `Approval ${approval.id.slice(0, 8)}`}
                      </CardTitle>
                      <CardDescription>
                        {new Date(approval.created_at).toLocaleString()}
                      </CardDescription>
                    </div>
                    {getStatusBadge(approval.status)}
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  {approval.amount_usd && (
                    <div className="flex items-center gap-2">
                      <DollarSign className="h-4 w-4 text-muted-foreground" />
                      <span className="text-sm font-medium">
                        Amount: ${approval.amount_usd.toFixed(2)}
                      </span>
                    </div>
                  )}

                  <div className="text-sm text-muted-foreground">
                    ID: {approval.id}
                  </div>

                  {approval.status === "pending" && (
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        onClick={() => {
                          setSelectedApproval(approval)
                          setDialogAction("approve")
                          setDialogOpen(true)
                        }}
                      >
                        <CheckCircle className="mr-2 h-4 w-4" />
                        Approve
                      </Button>
                      <Button
                        size="sm"
                        variant="destructive"
                        onClick={() => {
                          setSelectedApproval(approval)
                          setDialogAction("reject")
                          setDialogOpen(true)
                        }}
                      >
                        <XCircle className="mr-2 h-4 w-4" />
                        Reject
                      </Button>
                    </div>
                  )}

                  {approval.reason && (
                    <div className="text-sm text-muted-foreground">
                      Reason: {approval.reason}
                    </div>
                  )}
                </CardContent>
              </Card>
            </motion.div>
          ))
        )}
      </div>

      <AlertDialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>
              {dialogAction === "approve" ? "Approve Request" : "Reject Request"}
            </AlertDialogTitle>
            <AlertDialogDescription>
              Are you sure you want to {dialogAction} this request?
              {selectedApproval?.amount_usd && (
                <span className="block mt-2 font-medium">
                  Amount: ${selectedApproval.amount_usd.toFixed(2)}
                </span>
              )}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction onClick={handleAction}>
              {dialogAction === "approve" ? "Approve" : "Reject"}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </motion.div>
  )
}
