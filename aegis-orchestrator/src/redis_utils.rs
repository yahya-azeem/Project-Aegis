use redis::{Client, RedisResult, AsyncCommands};
use redis::aio::MultiplexedConnection;

pub struct RedisClient {
    client: Client,
}

impl RedisClient {
    pub fn new(redis_url: &str) -> RedisResult<Self> {
        let client = Client::open(redis_url)?;
        Ok(RedisClient { client })
    }

    pub async fn get_async_connection(&self) -> RedisResult<MultiplexedConnection> {
        self.client.get_multiplexed_async_connection().await
    }

    pub async fn lpop<T: redis::FromRedisValue + Send + Sync>(&self, key: &str) -> RedisResult<Option<T>> {
        let mut con = self.get_async_connection().await?;
        con.lpop(key, None).await
    }

    pub async fn rpush<K: redis::ToRedisArgs + Send + Sync, V: redis::ToRedisArgs + Send + Sync>(&self, key: K, value: V) -> RedisResult<()> {
        let mut con = self.get_async_connection().await?;
        con.rpush(key, value).await
    }

    pub async fn set<K: redis::ToRedisArgs + Send + Sync, V: redis::ToRedisArgs + Send + Sync>(&self, key: K, value: V) -> RedisResult<()> {
        let mut con = self.get_async_connection().await?;
        con.set(key, value).await
    }

    pub async fn get<T: redis::FromRedisValue + Send + Sync, K: redis::ToRedisArgs + Send + Sync>(&self, key: K) -> RedisResult<T> {
        let mut con = self.get_async_connection().await?;
        con.get(key).await
    }

    pub async fn sadd<K: redis::ToRedisArgs + Send + Sync, V: redis::ToRedisArgs + Send + Sync>(&self, key: K, value: V) -> RedisResult<()> {
        let mut con = self.get_async_connection().await?;
        con.sadd(key, value).await
    }

    pub async fn srem<K: redis::ToRedisArgs + Send + Sync, V: redis::ToRedisArgs + Send + Sync>(&self, key: K, value: V) -> RedisResult<()> {
        let mut con = self.get_async_connection().await?;
        con.srem(key, value).await
    }

    pub async fn scard<T: redis::FromRedisValue + Send + Sync, K: redis::ToRedisArgs + Send + Sync>(&self, key: K) -> RedisResult<T> {
        let mut con = self.get_async_connection().await?;
        con.scard(key).await
    }

    pub async fn llen<T: redis::FromRedisValue + Send + Sync, K: redis::ToRedisArgs + Send + Sync>(&self, key: K) -> RedisResult<T> {
        let mut con = self.get_async_connection().await?;
        con.llen(key).await
    }
}
