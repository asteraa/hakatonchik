import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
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
} from '@mui/material';
import {
  Add,
  Refresh,
  Visibility,
  Edit,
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
  updated_at: string;
}

const API_BASE_URL = 'http://localhost:8000';

interface RequestsPageProps {
  user: User;
}

const RequestsPage: React.FC<RequestsPageProps> = ({ user }) => {
  const [requests, setRequests] = useState<Request[]>([]);
  const [loading, setLoading] = useState(true);
  const [createRequestOpen, setCreateRequestOpen] = useState(false);
  const [viewRequestOpen, setViewRequestOpen] = useState(false);
  const [selectedRequest, setSelectedRequest] = useState<Request | null>(null);
  const [newRequest, setNewRequest] = useState({
    resource_name: '',
    resource_type: '',
    justification: '',
    requested_access_duration: 30,
    priority: 'medium',
  });

  useEffect(() => {
    loadRequests();
  }, []);

  const loadRequests = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/requests`);
      setRequests(response.data);
    } catch (error) {
      console.error('Ошибка загрузки заявок:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateRequest = async () => {
    try {
      await axios.post(`${API_BASE_URL}/requests`, newRequest);
      setCreateRequestOpen(false);
      setNewRequest({
        resource_name: '',
        resource_type: '',
        justification: '',
        requested_access_duration: 30,
        priority: 'medium',
      });
      loadRequests();
    } catch (error) {
      console.error('Ошибка создания заявки:', error);
    }
  };

  const handleViewRequest = (request: Request) => {
    setSelectedRequest(request);
    setViewRequestOpen(true);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return 'warning';
      case 'approved':
        return 'success';
      case 'rejected':
        return 'error';
      default:
        return 'default';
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

  const getStatusText = (status: string) => {
    switch (status) {
      case 'pending':
        return 'Ожидает рассмотрения';
      case 'approved':
        return 'Одобрено';
      case 'rejected':
        return 'Отклонено';
      default:
        return status;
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
          Заявки на доступ
        </Typography>
        <Box>
          <Button
            variant="outlined"
            startIcon={<Refresh />}
            onClick={loadRequests}
            sx={{ mr: 2 }}
          >
            Обновить
          </Button>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => setCreateRequestOpen(true)}
          >
            Новая заявка
          </Button>
        </Box>
      </Box>

      {requests.length === 0 ? (
        <Card>
          <CardContent>
            <Alert severity="info">
              У вас пока нет заявок на доступ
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
                <TableCell>Статус</TableCell>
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
                      label={getStatusText(request.status)}
                      color={getStatusColor(request.status) as any}
                      size="small"
                    />
                  </TableCell>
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
                      onClick={() => handleViewRequest(request)}
                      color="primary"
                    >
                      <Visibility />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      {/* Диалог создания заявки */}
      <Dialog open={createRequestOpen} onClose={() => setCreateRequestOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>Новая заявка на доступ</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 1 }}>
            <TextField
              fullWidth
              label="Название ресурса"
              value={newRequest.resource_name}
              onChange={(e) => setNewRequest({ ...newRequest, resource_name: e.target.value })}
              sx={{ mb: 2 }}
            />
            
            <TextField
              fullWidth
              label="Тип ресурса"
              value={newRequest.resource_type}
              onChange={(e) => setNewRequest({ ...newRequest, resource_type: e.target.value })}
              sx={{ mb: 2 }}
            />
            
            <TextField
              fullWidth
              label="Обоснование"
              multiline
              rows={4}
              value={newRequest.justification}
              onChange={(e) => setNewRequest({ ...newRequest, justification: e.target.value })}
              sx={{ mb: 2 }}
            />
            
            <TextField
              fullWidth
              label="Срок доступа (дни)"
              type="number"
              value={newRequest.requested_access_duration}
              onChange={(e) => setNewRequest({ ...newRequest, requested_access_duration: parseInt(e.target.value) })}
              sx={{ mb: 2 }}
            />
            
            <FormControl fullWidth>
              <InputLabel>Приоритет</InputLabel>
              <Select
                value={newRequest.priority}
                onChange={(e) => setNewRequest({ ...newRequest, priority: e.target.value })}
              >
                <MenuItem value="low">Низкий</MenuItem>
                <MenuItem value="medium">Средний</MenuItem>
                <MenuItem value="high">Высокий</MenuItem>
                <MenuItem value="critical">Критический</MenuItem>
              </Select>
            </FormControl>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCreateRequestOpen(false)}>Отмена</Button>
          <Button onClick={handleCreateRequest} variant="contained">
            Создать заявку
          </Button>
        </DialogActions>
      </Dialog>

      {/* Диалог просмотра заявки */}
      <Dialog open={viewRequestOpen} onClose={() => setViewRequestOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>
          Заявка: {selectedRequest?.resource_name}
        </DialogTitle>
        <DialogContent>
          {selectedRequest && (
            <Box sx={{ pt: 1 }}>
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Название ресурса
                </Typography>
                <Typography variant="body1">
                  {selectedRequest.resource_name}
                </Typography>
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Тип ресурса
                </Typography>
                <Typography variant="body1">
                  {selectedRequest.resource_type}
                </Typography>
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Обоснование
                </Typography>
                <Typography variant="body1">
                  {selectedRequest.justification}
                </Typography>
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Срок доступа
                </Typography>
                <Typography variant="body1">
                  {selectedRequest.requested_access_duration} дней
                </Typography>
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Статус
                </Typography>
                <Chip
                  label={getStatusText(selectedRequest.status)}
                  color={getStatusColor(selectedRequest.status) as any}
                />
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Приоритет
                </Typography>
                <Chip
                  label={getPriorityText(selectedRequest.priority)}
                  color={getPriorityColor(selectedRequest.priority) as any}
                />
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Создано
                </Typography>
                <Typography variant="body1">
                  {new Date(selectedRequest.created_at).toLocaleString()}
                </Typography>
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" color="textSecondary">
                  Обновлено
                </Typography>
                <Typography variant="body1">
                  {new Date(selectedRequest.updated_at).toLocaleString()}
                </Typography>
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setViewRequestOpen(false)}>Закрыть</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default RequestsPage;

