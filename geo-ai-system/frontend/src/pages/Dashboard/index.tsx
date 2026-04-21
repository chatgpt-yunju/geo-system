import { useEffect, useState } from 'react'
import { Row, Col, Card, Statistic, Table, Tag, Progress, Spin } from 'antd'
import { TeamOutlined, TagsOutlined, ScheduleOutlined, EyeOutlined, RiseOutlined } from '@ant-design/icons'
import type { ProgressProps } from 'antd'

interface DashboardData {
  total_enterprises: number
  total_keywords: number
  active_tasks: number
  total_exposure_24h: number
  period_comparison: {
    exposure_change: string
    rank_improvement: string
  }
  platform_distribution: Record<string, { percentage: number; exposure: number }>
}

interface Task {
  id: number
  enterprise: string
  task: string
  platform: string
  status: 'success' | 'pending'
  time: string
}

interface PlatformStat {
  platform: string
  exposure: number
  percentage: number
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // 模拟API加载
    setLoading(true)
    setTimeout(() => {
      const mockData: DashboardData = {
        total_enterprises: 25,
        total_keywords: 156,
        active_tasks: 8,
        total_exposure_24h: 4580,
        period_comparison: {
          exposure_change: '+18.5%',
          rank_improvement: '+2.3'
        },
        platform_distribution: {
          deepseek: { percentage: 28, exposure: 1282 },
          doubao: { percentage: 22, exposure: 1008 },
          wenxin: { percentage: 24, exposure: 1099 },
          tongyi: { percentage: 14, exposure: 641 },
          yuanbao: { percentage: 12, exposure: 550 }
        }
      }
      setData(mockData)
      setLoading(false)
    }, 500)
  }, [])

  const platformData: PlatformStat[] = data ? Object.entries(data.platform_distribution).map(([key, value]) => ({
    platform: {
      deepseek: 'DeepSeek',
      doubao: '豆包',
      wenxin: '文心一言',
      tongyi: '通义千问',
      yuanbao: '腾讯元宝',
    }[key] || key,
    ...value,
  })) : []

  const recentTasks: Task[] = [
    { id: 1, enterprise: '示例科技', task: '内容投喂', platform: 'DeepSeek', status: 'success', time: '2分钟前' },
    { id: 2, enterprise: '创新能源', task: '效果验证', platform: '豆包', status: 'pending', time: '5分钟前' },
    { id: 3, enterprise: '智能物流', task: '内容投喂', platform: '文心一言', status: 'success', time: '10分钟前' },
  ]

  const platformColumns = [
    { title: '平台', dataIndex: 'platform', key: 'platform' },
    { title: '曝光量', dataIndex: 'exposure', key: 'exposure' },
    {
      title: '占比',
      dataIndex: 'percentage',
      key: 'percentage',
      render: (percent: number) => <Progress percent={percent} size="small" />
    }
  ]

  const taskColumns = [
    { title: '企业', dataIndex: 'enterprise', key: 'enterprise' },
    { title: '任务', dataIndex: 'task', key: 'task' },
    { title: '平台', dataIndex: 'platform', key: 'platform' },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => <Tag color={status === 'success' ? 'success' : 'processing'}>
        {status === 'success' ? '成功' : '进行中'}
      </Tag>
    },
    { title: '时间', dataIndex: 'time', key: 'time' }
  ]

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
        <Spin size="large" tip="加载中..." />
      </div>
    )
  }

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>数据看板</h1>

      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="企业总数"
              value={data?.total_enterprises || 0}
              prefix={<TeamOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="关键词总数"
              value={data?.total_keywords || 0}
              prefix={<TagsOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="活跃任务"
              value={data?.active_tasks || 0}
              prefix={<ScheduleOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="24小时曝光量"
              value={data?.total_exposure_24h || 0}
              prefix={<EyeOutlined />}
              suffix={<span style={{ fontSize: 14, color: '#52c41a' }}><RiseOutlined /> {data?.period_comparison?.exposure_change || '+0%'}</span>}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={16}>
        <Col xs={24} lg={12}>
          <Card title="平台数据" style={{ marginBottom: 24 }}>
            <Table dataSource={platformData} columns={platformColumns} pagination={false} size="small" rowKey="platform" />
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="最近任务">
            <Table dataSource={recentTasks} columns={taskColumns} pagination={false} size="small" rowKey="id" />
          </Card>
        </Col>
      </Row>
    </div>
  )
}
