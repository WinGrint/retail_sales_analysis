-- 01 建表: 零售订单原始表 (MySQL 8.0+ 语法)
-- 字段为英文名便于 SQL 编写, 中文含义见 README 数据字典
-- 生产环境如需 InnoDB, 可在表定义后追加: ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
DROP TABLE IF EXISTS retail_orders_raw;

CREATE TABLE retail_orders_raw (
    order_id       VARCHAR(30),    -- 订单号
    order_date     DATE,           -- 下单日期
    ship_date      DATE,           -- 发货日期
    region         VARCHAR(20),    -- 大区
    city           VARCHAR(20),    -- 城市
    store          VARCHAR(30),    -- 门店
    channel        VARCHAR(10),    -- 渠道(线上/线下)
    category       VARCHAR(20),    -- 品类
    sub_category   VARCHAR(20),    -- 子品类
    product_name   VARCHAR(50),    -- 商品名称
    quantity       INT,            -- 数量
    unit_price     DECIMAL(12, 2), -- 单价
    discount       DECIMAL(6, 4),  -- 折扣率
    sales          DECIMAL(12, 2), -- 销售额
    profit         DECIMAL(12, 2), -- 利润
    return_flag    VARCHAR(2),     -- 是否退货(是/否)
    customer_level VARCHAR(20)     -- 客户等级
);
