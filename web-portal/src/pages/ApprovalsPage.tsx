import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Chip,
  Alert,
  CircularProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
} from '@mui/material';
import {
  Check,
  Close,
  Refresh,
  Visibility,
} from '@mui/icons-material';
import axios from 'axios';

interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: string;
  department?: string;
  is_active: boolean;
}

interface Request {
  id: number;
  resource_name: string;
  resource_type: string;
  justification: string;
  requested_access_duration: number;
  status: string;
  priority: string;
  created_at: string;
  user_id: number;
}

interface Approval {
  id: number;
  request_id: number;
  approver_id: number;
  approval_type: string;
  status: string;
  comments?: string;
  approved_at?: string;
  created_at: string;
}

const API_BASE_URL = 'http://localhost:8000';

interface ApprovalsPageProps {
  user: User;
}

const ApprovalsPage: React.FC<ApprovalsPageProps> = ({ user }) => {
  const [requests, setRequests] = useState<Request[]>([]);
  const [loading, setLoading] = useState(true);
  const [approvalDialogOpen, setApprovalDialogOpen] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState<Request | null>(null);
  const [approvalComment, setApprovalComment] = useState('');
  const [approvalAction, setApprovalAction] = useState<'approve' | 'reject'>('approve');

  useEffect(() => {
    loadPendingRequests();
  }, []);

  const loadPendingRequests = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/requests?status=pending`);
      setRequests(response.data);
    } catch (error) {
      console.error('Ошибка загрузки заявок:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleApproval = (request: Request, action: 'approve' | 'reject') => {
    setSelectedRequest(request);
    setApprovalAction(action);
    setApprovalComment('');
    setApprovalDialogOpen(true);
  };

  const submitApproval = async () => {
    if (!selectedRequest) return;

    try {
      const approvalData = {
        request_id: selectedRequest.id,
        approver_id: user.id,
        approval_type: user.role === 'admin' ? 'admin' : user.role === 'security' ? 'security' : 'manager',
        status: approvalAction === 'approve' ? 'approved' : 'rejected',
        comments: approvalComment,
      };

      await axios.post(`${API_BASE_URL}/approvals`, approvalData);
      
      setApprovalDialogOpen(false);
      loadPendingRequests();
    } catch (error) {
      console.error('Ошибка обработки заявки:', error);
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'low':
        return 'default';
      case 'medium':
        return 'primary';
      case 'high':
        return 'warning';
      case 'critical':
        return 'error';
      default:
        return 'default';
    }
  };

  const getPriorityText = (priority: string) => {
    switch (priority) {
      case 'low':
        return 'Низкий';
      case 'medium':
        return 'Средний';
      case 'high':
        return 'Высокий';
      case 'critical':
        return 'Критический';
      default:
        return priority;
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" sx={{ mb: 3 }}>
        <Typography variant="h4">
          Согласования
        </Typography>
        <Button
          variant="outlined"
          startIcon={<Refresh />}
          onClick={loadPendingRequests}
        >
          Обновить
        </Button>
      </Box>

      {requests.length === 0 ? (
        <Card>
          <CardContent>
            <Alert severity="info">
              Нет заявок, ожидающих согласования
            </Alert>
          </CardContent>
        </Card>
      ) : (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Ресурс</TableCell>
                <TableCell>Тип</TableCell>
                <TableCell>Приоритет</TableCell>
                <TableCell>Срок (дни)</TableCell>
                <TableCell>Создано</TableCell>
                <TableCell>Действия</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {requests.map((request) => (
                <TableRow key={request.id}>
                  <TableCell>
                    <Typography variant="subtitle2" fontWeight="bold">
                      {request.resource_name}
                    </Typography>
                  </TableCell>
                  <TableCell>{request.resource_type}</TableCell>
                  <TableCell>
                    <Chip
                      label={getPriorityText(request.priority)}
                      color={getPriorityColor(request.priority) as any}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>{request.requested_access_duration}</TableCell>
                  <TableCell>
                    {new Date(request.created_at).toLocaleDateString()}
                  </TableCell>
                  <TableCell>
                    <IconButton
                      onClick={() => handleApproval(request, 'approve')}
                      color="success"
                      sx={{ mr: 1 }}
                    >
                      <Check />
                    </IconButton>
                    <IconButton
                      onClick={() => handleApproval(request, 'reject')}
                      color="error"
                    >
                      <Close />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      {/* Диалог согласования */}
      <Dialog open={approvalDialogOpen} onClose={() => setApprovalDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          {approvalAction === 'approve' ? 'Одобрить заявку' : 'Отклонить заявку'}
        </DialogTitle>
        <DialogContent>
          {selectedRequest && (
            <Box sx={{ pt: 1 }}>
              <Typography variant="body1" sx={{ mb: 2 }}>
                Заявка на доступ к ресурсу: <strong>{selectedRequest.resource_name}</strong>
              </Typography>
              
              <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                Обоснование: {selectedRequest.justification}
              </Typography>
              
              <TextField
                fullWidth
                label="Комментарий"
                multiline
                rows={3}
                value={approvalComment}
                onChange={(e) => setApprovalComment(e.target.value)}
                placeholder={approvalAction === 'approve' ? 'Добавьте комментарий к одобрению...' : 'Укажите причину отклонения...'}
              />
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setApprovalDialogOpen(false)}>Отмена</Button>
          <Button 
            onClick={submitApproval} 
            variant="contained"
            color={approvalAction === 'approve' ? 'success' : 'error'}
          >
            {approvalAction === 'approve' ? 'Одобрить' : 'Отклонить'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ApprovalsPage;

