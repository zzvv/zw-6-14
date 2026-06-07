USE housekeeping_db;

-- 为 orders 表添加三个维度评分字段
ALTER TABLE orders ADD COLUMN rating_attitude INT NULL AFTER rating;
ALTER TABLE orders ADD COLUMN rating_skill INT NULL AFTER rating_attitude;
ALTER TABLE orders ADD COLUMN rating_punctuality INT NULL AFTER rating_skill;

-- 为 worker_profiles 表添加三个维度评分字段
ALTER TABLE worker_profiles ADD COLUMN rating_attitude DECIMAL(2,1) DEFAULT 5.0 AFTER rating;
ALTER TABLE worker_profiles ADD COLUMN rating_skill DECIMAL(2,1) DEFAULT 5.0 AFTER rating_attitude;
ALTER TABLE worker_profiles ADD COLUMN rating_punctuality DECIMAL(2,1) DEFAULT 5.0 AFTER rating_skill;

-- 为已有评价数据回推三维度评分（以历史总分为默认值）
UPDATE orders SET rating_attitude = rating, rating_skill = rating, rating_punctuality = rating WHERE rating IS NOT NULL;

-- 重新计算 worker_profiles 的三维度平均分
UPDATE worker_profiles wp
INNER JOIN (
    SELECT 
        worker_id,
        COUNT(*) as cnt,
        AVG(rating) as avg_rating,
        AVG(rating_attitude) as avg_att,
        AVG(rating_skill) as avg_skill,
        AVG(rating_punctuality) as avg_pun
    FROM orders
    WHERE rating IS NOT NULL
    GROUP BY worker_id
) o ON wp.user_id = o.worker_id
SET 
    wp.review_count = o.cnt,
    wp.rating = o.avg_rating,
    wp.rating_attitude = o.avg_att,
    wp.rating_skill = o.avg_skill,
    wp.rating_punctuality = o.avg_pun;
