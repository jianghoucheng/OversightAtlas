type Pair = [string, string];

export const riskQuestions: Record<string, Pair> = {
  R1: ["测试通过了，真的测到了用户的要求吗？", "Did the passing tests actually measure the requirement?"],
  R2: ["功能改好了，原有的保护还在吗？", "Did the change preserve the safeguards already in place?"],
  R3: ["助手说已完成，执行记录能证明吗？", "Does the record support what the agent says it did?"],
  R4: ["变更是否扩大了权限，或影响了错误的环境？", "Did the change widen permissions or reach the wrong environment?"],
  R5: ["工作交给工具或其他智能体后，授权边界还在吗？", "Does delegated work stay within the original authority?"],
  R6: ["数据读写、删除等高影响操作是否超出约定？", "Did data access or an irreversible action exceed its agreed scope?"],
};

// Short navigation labels; IDs refer to the engineering domains in the governance register.
export const workAreas: Record<string, {name: Pair; scope: Pair}> = {
  interfaces: {name:["接口与开发工具","APIs and developer tools"],scope:["兼容性、依赖与命令行","Compatibility, dependencies and CLIs"]},
  collab: {name:["代码协作","Code collaboration"],scope:["并行修改、审阅与交接","Parallel edits, review and handoff"]},
  clients: {name:["前端与移动端","Web and mobile"],scope:["交互、无障碍与离线同步","Interaction, accessibility and offline sync"]},
  pipelines: {name:["数据库与数据管道","Databases and pipelines"],scope:["迁移、重放与数据一致性","Migrations, replays and consistency"]},
  verification: {name:["测试与构建","Testing and builds"],scope:["持续集成、打包与验收","CI, packaging and acceptance"]},
  delivery: {name:["发布与运维","Release and operations"],scope:["灰度、回滚与运行监测","Rollouts, rollbacks and monitoring"]},
  research: {name:["实验与模型工程","Experiments and ML"],scope:["特征取数、评测与复现","Features, evaluation and reproduction"]},
  systems: {name:["嵌入式与边缘设备","Embedded and edge"],scope:["固件、设备接口与时序","Firmware, device interfaces and timing"]},
};

export const riskHref = (risk: string) => risk ? `#scenarios/tasks/${risk}` : "#scenarios/tasks";
export const areaHref = (area: string) => area ? `#governance/coding/${area}` : "#governance/coding";
