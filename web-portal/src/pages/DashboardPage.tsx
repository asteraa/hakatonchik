import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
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
} from '@mui/material';
import {
  Add,
  Security,
  RequestPage,
  Notifications,
  TrendingUp,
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
}

interface Notification {
  id: number;
  title: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  created_at: string;
}

interface DashboardStats {
  total_requests: number;
  pending_requests: number;
  approved_requests: number;
  total_secrets: number;
}

const API_BASE_URL = 'http://localhost:8000';

interface DashboardPageProps {
  user: User;
}

const DashboardPage: React.FC<DashboardPageProps> = ({ user }) => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentRequests, setRecentRequests] = useState<Request[]>([]);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);
  const [createRequestOpen, setCreateRequestOpen] = useState(false);
  const [newRequest, setNewRequest] = useState({
    resource_name: '',
    resource_type: '',
    justification: '',
    requested_access_duration: 30,
    priority: 'medium',
  });

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      
      // Загрузка статистики
      const statsResponse = await axios.get(`${API_BASE_URL}/requests`);
      const requests = statsResponse.data;
      
      const dashboardStats: DashboardStats = {
        total_requests: requests.length,
        pending_requests: requests.filter((r: Request) => r.status === 'pending').length,
        approved_requests: requests.filter((r: Request) => r.status === 'approved').length,
        total_secrets: 0, // Будет загружено отдельно
      };
      
      setStats(dashboardStats);
      
      // Загрузка последних заявок
      const recentRequestsData = requests.slice(0, 5);
      setRecentRequests(recentRequestsData);
      
      // Загрузка уведомлений
      const notificationsResponse = await axios.get(`${API_BASE_URL}/notifications?limit=5`);
      setNotifications(notificationsResponse.data);
      
    } catch (error) {
      console.error('Ошибка загрузки данных:', error);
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
      loadDashboardData();
    } catch (error) {
      console.error('Ошибка создания заявки:', error);
    }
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

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        Добро пожаловать, {user.full_name}!
      </Typography>
      
      {/* Статистика */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <RequestPage color="primary" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Всего заявок
                  </Typography>
                  <Typography variant="h4">
                    {stats?.total_requests || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <Security color="warning" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Ожидают рассмотрения
                  </Typography>
                  <Typography variant="h4">
                    {stats?.pending_requests || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <TrendingUp color="success" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Одобрено
                  </Typography>
                  <Typography variant="h4">
                    {stats?.approved_requests || 0}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center">
                <Notifications color="info" sx={{ mr: 2, fontSize: 40 }} />
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Уведомления
                  </Typography>
                  <Typography variant="h4">
                    {notifications.filter(n => !n.is_read).length}
                  </Typography>
                </Box>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        {/* Последние заявки */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
                <Typography variant="h6">
                  Последние заявки
                </Typography>
                <Button
                  variant="contained"
                  startIcon={<Add />}
                  onClick={() => setCreateRequestOpen(true)}
                >
                  Новая заявка
                </Button>
              </Box>
              
              {recentRequests.length === 0 ? (
                <Alert severity="info">
                  У вас пока нет заявок на доступ
                </Alert>
              ) : (
                <Box>
                  {recentRequests.map((request) => (
                    <Box
                      key={request.id}
                      sx={{
                        p: 2,
                        border: '1px solid #333',
                        borderRadius: 1,
                        mb: 1,
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                      }}
                    >
                      <Box>
                        <Typography variant="subtitle1" fontWeight="bold">
                          {request.resource_name}
                        </Typography>
                        <Typography variant="body2" color="textSecondary">
                          {request.resource_type} • {new Date(request.created_at).toLocaleDateString()}
                        </Typography>
                      </Box>
                      <Box display="flex" gap={1}>
                        <Chip
                          label={request.status}
                          color={getStatusColor(request.status) as any}
                          size="small"
                        />
                        <Chip
                          label={request.priority}
                          color={getPriorityColor(request.priority) as any}
                          size="small"
                        />
                      </Box>
                    </Box>
                  ))}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Уведомления */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2 }}>
                Последние уведомления
              </Typography>
              
              {notifications.length === 0 ? (
                <Alert severity="info">
                  Уведомлений нет
                </Alert>
              ) : (
                <Box>
                  {notifications.map((notification) => (
                    <Box
                      key={notification.id}
                      sx={{
                        p: 2,
                        border: '1px solid #333',
                        borderRadius: 1,
                        mb: 1,
                        backgroundColor: notification.is_read ? 'transparent' : '#1f538d20',
                      }}
                    >
                      <Typography variant="subtitle2" fontWeight="bold">
                        {notification.title}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        {notification.message}
                      </Typography>
                      <Typography variant="caption" color="textSecondary">
                        {new Date(notification.created_at).toLocaleString()}
                      </Typography>
                    </Box>
                  ))}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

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
    </Box>
  );
};

export default DashboardPage;

