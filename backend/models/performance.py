import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import statistics
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

class PerformanceMonitor:
    def __init__(self):
        self.metrics = defaultdict(list)
        self.response_times = deque(maxlen=1000)  # Keep last 1000 response times
        self.operation_counts = defaultdict(int)
        self.error_counts = defaultdict(int)
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'total_requests': 0
        }
        self.start_time = datetime.now()
        
    def record_operation(self, operation: str, response_time: float, success: bool):
        """Record operation metrics"""
        try:
            timestamp = datetime.now()
            
            # Record response time
            self.response_times.append(response_time)
            
            # Record operation
            operation_data = {
                'operation': operation,
                'response_time': response_time,
                'success': success,
                'timestamp': timestamp.isoformat()
            }
            
            self.metrics[operation].append(operation_data)
            
            # Update counters
            self.operation_counts[operation] += 1
            if not success:
                self.error_counts[operation] += 1
            
            # Keep only last 100 operations per type
            if len(self.metrics[operation]) > 100:
                self.metrics[operation] = self.metrics[operation][-100:]
                
        except Exception as e:
            logger.error(f"Failed to record operation metrics: {str(e)}")
    
    def record_cache_hit(self, operation: str = "query_processing"):
        """Record cache hit"""
        self.cache_stats['hits'] += 1
        self.cache_stats['total_requests'] += 1
    
    def record_cache_miss(self, operation: str = "query_processing"):
        """Record cache miss"""
        self.cache_stats['misses'] += 1
        self.cache_stats['total_requests'] += 1
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics"""
        try:
            metrics_data = {}
            
            # Calculate metrics for each operation type
            for operation, operations in self.metrics.items():
                if not operations:
                    continue
                
                response_times = [op['response_time'] for op in operations]
                success_operations = [op for op in operations if op['success']]
                
                metrics_data[operation] = {
                    'total_requests': len(operations),
                    'successful_requests': len(success_operations),
                    'failed_requests': len(operations) - len(success_operations),
                    'success_rate': len(success_operations) / len(operations) * 100 if operations else 0,
                    'avg_response_time': statistics.mean(response_times) if response_times else 0,
                    'min_response_time': min(response_times) if response_times else 0,
                    'max_response_time': max(response_times) if response_times else 0,
                    'median_response_time': statistics.median(response_times) if response_times else 0,
                    'p95_response_time': self._calculate_percentile(response_times, 95),
                    'p99_response_time': self._calculate_percentile(response_times, 99)
                }
            
            # Overall metrics
            all_response_times = list(self.response_times)
            metrics_data['overall'] = {
                'total_operations': sum(self.operation_counts.values()),
                'total_errors': sum(self.error_counts.values()),
                'uptime_seconds': (datetime.now() - self.start_time).total_seconds(),
                'avg_response_time': statistics.mean(all_response_times) if all_response_times else 0,
                'p95_response_time': self._calculate_percentile(all_response_times, 95),
                'p99_response_time': self._calculate_percentile(all_response_times, 99),
                'cache_hit_rate': self.cache_stats['hits'] / self.cache_stats['total_requests'] * 100 if self.cache_stats['total_requests'] > 0 else 0
            }
            
            return metrics_data
            
        except Exception as e:
            logger.error(f"Failed to get metrics: {str(e)}")
            return {}
    
    def _calculate_percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile from data"""
        if not data:
            return 0
        
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        if index >= len(sorted_data):
            index = len(sorted_data) - 1
        
        return sorted_data[index]
    
    async def get_dashboard_data(self) -> Dict[str, Any]:
        """Get comprehensive dashboard data"""
        try:
            metrics = self.get_metrics()
            
            # Get recent operations (last 24 hours)
            recent_operations = []
            cutoff_time = datetime.now() - timedelta(hours=24)
            
            for operation, operations in self.metrics.items():
                recent_ops = [
                    op for op in operations 
                    if datetime.fromisoformat(op['timestamp']) > cutoff_time
                ]
                recent_operations.extend(recent_ops)
            
            # Sort by timestamp
            recent_operations.sort(key=lambda x: x['timestamp'], reverse=True)
            
            # System status
            system_status = {
                'status': 'healthy',
                'uptime': (datetime.now() - self.start_time).total_seconds(),
                'active_connections': self._get_active_connections(),
                'memory_usage': self._get_memory_usage(),
                'cpu_usage': self._get_cpu_usage()
            }
            
            # Performance trends (hourly for last 24 hours)
            performance_trends = self._calculate_performance_trends()
            
            dashboard_data = {
                'metrics': metrics,
                'recent_operations': recent_operations[:50],  # Last 50 operations
                'system_status': system_status,
                'cache_stats': self.cache_stats,
                'performance_trends': performance_trends,
                'alerts': self._check_alerts(metrics)
            }
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"Failed to get dashboard data: {str(e)}")
            return {}
    
    def _get_active_connections(self) -> int:
        """Get number of active connections (mock implementation)"""
        # In a real implementation, this would check actual database connections
        return 1
    
    def _get_memory_usage(self) -> Dict[str, float]:
        """Get memory usage (mock implementation)"""
        import psutil
        try:
            process = psutil.Process()
            memory_info = process.memory_info()
            return {
                'rss': memory_info.rss / 1024 / 1024,  # MB
                'vms': memory_info.vms / 1024 / 1024,  # MB
                'percent': process.memory_percent()
            }
        except:
            return {'rss': 0, 'vms': 0, 'percent': 0}
    
    def _get_cpu_usage(self) -> float:
        """Get CPU usage (mock implementation)"""
        import psutil
        try:
            return psutil.cpu_percent(interval=1)
        except:
            return 0
    
    def _calculate_performance_trends(self) -> List[Dict[str, Any]]:
        """Calculate performance trends over time"""
        trends = []
        now = datetime.now()
        
        # Calculate hourly trends for last 24 hours
        for i in range(24):
            hour_start = now - timedelta(hours=i+1)
            hour_end = now - timedelta(hours=i)
            
            hour_operations = []
            for operation, operations in self.metrics.items():
                hour_ops = [
                    op for op in operations
                    if hour_start <= datetime.fromisoformat(op['timestamp']) <= hour_end
                ]
                hour_operations.extend(hour_ops)
            
            if hour_operations:
                response_times = [op['response_time'] for op in hour_operations]
                success_rate = len([op for op in hour_operations if op['success']]) / len(hour_operations) * 100
                
                trends.append({
                    'hour': hour_start.strftime('%H:00'),
                    'timestamp': hour_start.isoformat(),
                    'avg_response_time': statistics.mean(response_times),
                    'success_rate': success_rate,
                    'operation_count': len(hour_operations)
                })
        
        return list(reversed(trends))
    
    def _check_alerts(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for performance alerts"""
        alerts = []
        
        # Check response time alerts
        if 'overall' in metrics:
            overall = metrics['overall']
            
            if overall['avg_response_time'] > 2.0:  # 2 seconds
                alerts.append({
                    'type': 'warning',
                    'message': f"High average response time: {overall['avg_response_time']:.2f}s",
                    'timestamp': datetime.now().isoformat()
                })
            
            if overall['success_rate'] < 95:  # 95% success rate
                alerts.append({
                    'type': 'error',
                    'message': f"Low success rate: {overall['success_rate']:.1f}%",
                    'timestamp': datetime.now().isoformat()
                })
            
            if overall['p95_response_time'] > 5.0:  # 5 seconds
                alerts.append({
                    'type': 'critical',
                    'message': f"High P95 response time: {overall['p95_response_time']:.2f}s",
                    'timestamp': datetime.now().isoformat()
                })
        
        # Check cache hit rate
        if self.cache_stats['total_requests'] > 10:
            hit_rate = self.cache_stats['hits'] / self.cache_stats['total_requests'] * 100
            if hit_rate < 30:  # Less than 30% cache hit rate
                alerts.append({
                    'type': 'warning',
                    'message': f"Low cache hit rate: {hit_rate:.1f}%",
                    'timestamp': datetime.now().isoformat()
                })
        
        return alerts
    
    def reset_metrics(self):
        """Reset all metrics"""
        self.metrics.clear()
        self.response_times.clear()
        self.operation_counts.clear()
        self.error_counts.clear()
        self.cache_stats = {'hits': 0, 'misses': 0, 'total_requests': 0}
        self.start_time = datetime.now()
        logger.info("Performance metrics reset")
    
    def export_metrics(self, file_path: str):
        """Export metrics to JSON file"""
        try:
            dashboard_data = asyncio.run(self.get_dashboard_data())
            
            with open(file_path, 'w') as f:
                json.dump(dashboard_data, f, indent=2, default=str)
            
            logger.info(f"Metrics exported to {file_path}")
            
        except Exception as e:
            logger.error(f"Failed to export metrics: {str(e)}")
            raise Exception(f"Failed to export metrics: {str(e)}")
