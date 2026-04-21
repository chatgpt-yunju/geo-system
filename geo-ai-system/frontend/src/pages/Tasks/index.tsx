import { useState, useEffect } from 'react'
import { Table, Card, Button, Space, Tag, Modal, Form, Select, DatePicker, Input, Tabs, Progress } from 'antd'
import { PlusOutlined, PlayCircleOutlined, PauseCircleOutlined, DeleteOutlined, EyeOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'

interface Task {
  id: number
  enterprise_id: number
  enterprise_name: string
  platform_id: number
  platform_name: string
  task_type: string
  name: string
  status: string
  progress: number
  total_items: number
  completed_items: number
  scheduled_at: string
  started_at: string | null
  completed_at: string | null
}

export default function Tasks() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [logModalVisible, setLogModalVisible] = useState(false)
  const [selectedTask, setSelectedTask] = useState<Task | null>(null)
  const [activeTab, setActiveTab] = useState('all')
  const [form] = Form.useForm()

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = () => {
    setLoading(true)
    const mockTasks: Task[] = [
      { id: 1, enterprise_id: 1, enterprise_name: '示例科技', platform_id: 1, platform_name: 'DeepSeek', task_type: 'feed', name: '示例科技-DeepSeek投喂', status: 'running', progress: 65, total_items: 20, completed_items: 13, scheduled_at: dayjs().format('YYYY-MM-DD HH:mm'), started_at: dayjs().format('YYYY-MM-DD HH:mm'), completed_at: null },
      { id: 2, enterprise_id: 2, platform_name: '豆包', platform_id: 2, enterprise_name: '创新能源', task_type: 'validate', name: '创新能源-效果验证', status: 'success', progress: 100, total_items: 10, completed_items: 10, scheduled_at: dayjs().subtract(1, 'day').format('YYYY-MM-DD HH:mm'), started_at: dayjs().subtract(1, 'day').format('YYYY-MM-DD HH:mm'), completed_at: dayjs().format('YYYY-MM-DD HH:mm') },
      { id: 3, enterprise_id: 3, platform_name: '文心一言', platform_id: 3, enterprise_name: '智能物流', task_type: 'feed', name: '智能物流-文心一言投喂', status: 'pending', progress: 0, total_items: 15, completed_items: 0, scheduled_at: dayjs().add(1, 'hour').format('YYYY-MM-DD HH:mm'), started_at: null, completed_at: null },
    ]
    setTimeout(() => {
      setTasks(mockTasks)
      setLoading(false)
    }, 500)
  }

  const handleAdd = () => {
    form.resetFields()
    setModalVisible(true)
  }

  const handleExecute = (task: Task) => {
    Modal.confirm({
      title: '确认执行',
      content: `立即执行任务"${task.name}"？`,
      onOk: () => {
        setTasks(tasks.map(t => t.id === task.id ? { ...t, status: 'running', started_at: dayjs().format('YYYY-MM-DD HH:mm') } : t))
      }
    })
  }

  const handleViewLogs = (task: Task) => {
    setSelectedTask(task)
    setLogModalVisible(true)
  }

  const getTaskTypeLabel = (type: string) => {
    const types: Record<string, { label: string; color: string }> = {
      feed: { label: '内容投喂', color: 'blue' },
      validate: { label: '效果验证', color: 'green' },
      optimize: { label: '内容优化', color: 'purple' }
    }
    const { label, color } = types[type] || { label: type, color: 'default' }
    return <Tag color={color}>{label}</Tag>
  }

  const getStatusLabel = (status: string, progress: number) => {
    const statuses: Record<string, { label: string; color: string; icon: any }> = {
      pending: { label: '待执行', color: 'default', icon: null },
      running: { label: '执行中', color: 'processing', icon: null },
      success: { label: '已完成', color: 'success', icon: null },
      failed: { label: '失败', color: 'error', icon: null },
      cancelled: { label: '已取消', color: 'warning', icon: null }
    }
    const { label, color } = statuses[status] || { label: status, color: 'default' }
    return <Tag color={color}>{label}</Tag>
  }

  const filteredTasks = () => {
    if (activeTab === 'all') return tasks
    if (activeTab === 'running') return tasks.filter(t => t.status === 'running')
    if (activeTab === 'pending') return tasks.filter(t => t.status === 'pending')
    if (activeTab === 'completed') return tasks.filter(t => ['success', 'failed'].includes(t.status))
    return tasks
  }

  const columns = [
    { title: '任务名称', dataIndex: 'name', key: 'name', width: 220 },
    { title: '企业', dataIndex: 'enterprise_name', key: 'enterprise_name' },
    { title: '平台', dataIndex: 'platform_name', key: 'platform_name' },
    { title: '类型', dataIndex: 'task_type', key: 'task_type', render: getTaskTypeLabel },
    { title: '状态', dataIndex: 'status', key: 'status', render: (s: string, r: Task) => getStatusLabel(s, r.progress) },
    { title: '进度', dataIndex: 'progress', key: 'progress', render: (p: number) => <Progress percent={p} size="small" /> },
    { title: '计划时间', dataIndex: 'scheduled_at', key: 'scheduled_at' },
    {
      title: '操作',
      key: 'action',
      width: 220,
      render: (_: any, record: Task) => (
        <Space size="small">
          {record.status === 'pending' && (
            <Button icon={<PlayCircleOutlined />} size="small" type="primary" onClick={() => handleExecute(record)}>执行</Button>
          )}
          {record.status === 'running' && (
            <Button icon={<PauseCircleOutlined />} size="small" danger>暂停</Button>
          )}
          <Button icon={<EyeOutlined />} size="small" onClick={() => handleViewLogs(record)}>日志</Button>
          <Button icon={<DeleteOutlined />} size="small" danger>删除</Button>
        </Space>
      )
    }
  ]

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>任务管理</h1>

      <Card>
        <Tabs activeKey={activeTab} onChange={setActiveTab}>
          <Tabs.TabPane tab="全部任务" key="all" />
          <Tabs.TabPane tab="执行中" key="running" />
          <Tabs.TabPane tab="待执行" key="pending" />
          <Tabs.TabPane tab="已完成" key="completed" />
        </Tabs>

        <div style={{ marginBottom: 16 }}>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>创建任务</Button>
        </div>

        <Table columns={columns} dataSource={filteredTasks()} loading={loading} rowKey="id" pagination={{ pageSize: 10 }} />
      </Card>

      <Modal title="创建任务" open={modalVisible} onOk={() => setModalVisible(false)} onCancel={() => setModalVisible(false)} width={600">
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="任务名称" rules={[{ required: true }]}>
            <Input placeholder="请输入任务名称" />
          </Form.Item>
          <Form.Item name="task_type" label="任务类型">
            <Select options={[
              { value: 'feed', label: '内容投喂' },
              { value: 'validate', label: '效果验证' },
              { value: 'optimize', label: '内容优化' }
            ]} />
          </Form.Item>
          <Form.Item name="platform" label="目标平台">
            <Select options={[
              { value: 'deepseek', label: 'DeepSeek' },
              { value: 'doubao', label: '豆包' },
              { value: 'wenxin', label: '文心一言' },
              { value: 'tongyi', label: '通义千问' },
              { value: 'yuanbao', label: '腾讯元宝' }
            ]} />
          </Form.Item>
          <Form.Item name="scheduled_at" label="执行时间">
            <DatePicker showTime style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>

      <Modal title={`任务日志 - ${selectedTask?.name}`} open={logModalVisible} onCancel={() => setLogModalVisible(false)} footer={null} width={800}>
        <pre style={{ background: '#f5f5f5', padding: 16, borderRadius: 4, maxHeight: 400, overflow: 'auto' }}>
{`[2024-01-15 09:00:00] 任务创建成功
[2024-01-15 09:00:01] 开始准备投放内容
[2024-01-15 09:00:05] 内容生成完成，共15条
[2024-01-15 09:00:10] 开始投放到DeepSeek平台
[2024-01-15 09:00:15] 第1条内容投放成功
[2024-01-15 09:00:20] 第2条内容投放成功
...`}
        </pre>
      </Modal>
    </div>
  )
}
