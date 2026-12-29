/*
 * Shattered Pixel Dungeon 모드: 어나더 캐릭터
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;

//어나더 캐릭터: 영웅마다 하나씩 있는 또 다른 모습. 기본 캐릭터가 해금되면 함께 열림 (12-26, 사용자 요청 — 예전에는 한 번 클리어해야 했음).
//영웅 선택 화면에서 기본 캐릭터와 바꿔 고름. 두 갈래가 있음:
// - 같은 영웅의 다른 모습: 전사 ↔ 기사단장, 마법사 ↔ 마도사, 테이머 ↔ 소환사, 도박사 ↔ 마스터. 고른 판은 영웅에 another로 저장
// - 따로 만든 영웅이 어나더 자리에 서는 것(guest): 도적 ↔ 유물수집가, 사냥꾼 ↔ 정령사, 결투자 ↔ 마법 기사, 성직자 ↔ 뱀파이어. 영웅 자체가 다르므로 another는 쓰지 않음
public class AnotherMode {

	//영웅 선택 화면에서 어나더를 골랐는지
	public static boolean selected = false;

	//같은 영웅의 다른 모습(another)이 만들어져 있는 영웅
	public static boolean supported( HeroClass cls ){
		return cls == HeroClass.GAMBLER || cls == HeroClass.TAMER || cls == HeroClass.WARRIOR || cls == HeroClass.MAGE;
	}

	//어나더 자리에 서는 다른 영웅 (없으면 null)
	public static HeroClass guest( HeroClass base ){
		if (base == HeroClass.ROGUE)    return HeroClass.COLLECTOR;
		if (base == HeroClass.HUNTRESS) return HeroClass.ELEMENTALIST;
		if (base == HeroClass.DUELIST)  return HeroClass.MAGIC_KNIGHT;
		if (base == HeroClass.CLERIC)   return HeroClass.VAMPIRE;
		return null;
	}

	//그 영웅의 기본 캐릭터 (유물수집가 → 도적, 정령사 → 사냥꾼, 마법 기사 → 결투자, 뱀파이어 → 성직자, 나머지는 자신)
	public static HeroClass base( HeroClass cls ){
		if (cls == HeroClass.COLLECTOR)    return HeroClass.ROGUE;
		if (cls == HeroClass.ELEMENTALIST) return HeroClass.HUNTRESS;
		if (cls == HeroClass.MAGIC_KNIGHT) return HeroClass.DUELIST;
		if (cls == HeroClass.VAMPIRE)      return HeroClass.CLERIC;
		return cls;
	}

	public static boolean isGuest( HeroClass cls ){
		return base( cls ) != cls;
	}

	//영웅 선택 화면의 한 칸에서 실제로 고르게 되는 영웅
	public static HeroClass pick( HeroClass base, boolean another ){
		return another && guest( base ) != null ? guest( base ) : base;
	}

	//어나더가 있는 영웅인지
	public static boolean exists( HeroClass cls ){
		return supported( base( cls ) ) || guest( base( cls ) ) != null;
	}

	//영웅 선택 화면에서 고를 수 있는지: 기본 캐릭터가 해금되어 있으면 어나더도 열림
	public static boolean available( HeroClass cls ){
		return exists( cls ) && base( cls ).isUnlocked();
	}

	//지금 영웅으로 다시 시작할 때 영웅 선택 화면이 어느 쪽을 보여 줄지
	public static void follow( Hero hero ){
		selected = hero.another || isGuest( hero.heroClass );
	}

	public static String title( HeroClass cls ){
		HeroClass g = pick( cls, true );
		if (isGuest( g )) return g.title();
		return Messages.get( AnotherMode.class, cls.name().toLowerCase() + "_title" );
	}

	//영웅 정보 창의 긴 설명 (문단은 빈 줄로 나눔)
	public static String desc( HeroClass cls ){
		return Messages.get( AnotherMode.class, cls.name().toLowerCase() + "_desc" );
	}

	public static String shortDesc( HeroClass cls ){
		HeroClass g = pick( cls, true );
		if (isGuest( g )) return g.shortDesc();
		return Messages.get( AnotherMode.class, cls.name().toLowerCase() + "_short" );
	}

	//어나더 모습(그림)으로 그릴지. 화면마다 정함: 영웅 선택 화면은 고른 것, 기록 화면은 그 기록,
	// 그 밖에는 지금 판의 영웅. (null = 지금 판을 따름)
	public static Boolean lookOverride = null;

	public static boolean drawAnother( HeroClass cls ){
		if (!supported( cls )) return false;
		if (lookOverride != null) return lookOverride;
		Hero h = Dungeon.hero;
		return h != null && h.another && h.heroClass == cls;
	}

	//어나더가 아닌 기본 그림 (어나더 전용 그림이 있는지 견줄 때)
	public static String baseSplash( HeroClass cls ){
		Boolean was = lookOverride;
		lookOverride = false;
		String s = cls.splashArt();
		lookOverride = was;
		return s;
	}

	//전직해도 이름이 그대로인 어나더 (12-25, 사용자 요청): 기사단장·마도사 — 유파와 학파는 이름이 아니라 익힌 기술로만 봄
	public static boolean keepsTitle( HeroClass cls, boolean another ){
		return another && (cls == HeroClass.WARRIOR || cls == HeroClass.MAGE);
	}

	//기록·저장 칸에 쓰는 이름: 전직 전이면 어나더 이름
	public static String className( HeroClass cls, com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass sub, boolean another ){
		if (sub != null && sub != com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.NONE && (!keepsTitle( cls, another ) || sub.special())){
			Boolean was = lookOverride;
			lookOverride = another;
			String t = sub.title();
			lookOverride = was;
			return t;
		}
		return another && supported( cls ) ? title( cls ) : cls.title();
	}

	//어나더 모습으로 초상화를 만듦
	public static com.watabou.noosa.Image avatar( HeroClass cls, int tier, boolean another ){
		Boolean was = lookOverride;
		lookOverride = another;
		com.watabou.noosa.Image im = com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite.avatar( cls, tier );
		lookOverride = was;
		return im;
	}

	public static boolean isMaster( Hero hero ){
		return hero != null && hero.another && hero.heroClass == HeroClass.GAMBLER;
	}

	//어나더 전사 '기사단장' (12-25): 완전한 인장과 검술 (actors/buffs/KnightGuard·Swordsmanship, actors/hero/sword)
	public static boolean isKnight( Hero hero ){
		return hero != null && hero.another && hero.heroClass == HeroClass.WARRIOR;
	}

	//어나더 마법사 '마도사' (12-25): 마나와 마도서, 학파 (actors/buffs/Mana, actors/hero/magic)
	public static boolean isMagus( Hero hero ){
		return hero != null && hero.another && hero.heroClass == HeroClass.MAGE;
	}

	//어나더 테이머 '소환사'
	//소환사: 받는 모든 피해 +15% (Hero.damage)
	public static final float SUMMONER_FRAIL = 0.15f;

	public static boolean isSummoner( Hero hero ){
		return hero != null && hero.another && hero.heroClass == HeroClass.TAMER;
	}

	//소환사로 하는 판에서는 동료·캡슐 문구의 '테이머/동료/캡슐'을 '소환사/소환수/소환서'로 바꿔 보여 줌
	private static final String[] REWORD_KEYS = { "actors.mobs.tamerpartner.", "windows.wndtamer.", "ui.partnerpane.",
			"actors.mobs.summons.", "items.potions.potionofexperience.partner", "items.tamingcapsule.", "windows.wndcommand." };
	private static final String[][] REWORD_KO = {
			{"테이밍 캡슐로 포획한", "이차원 소환서로 소환한"}, {"포획", "소환"},
			{"캡슐에서", "소환서에서"}, {"캡슐로", "소환서로"}, {"캡슐을", "소환서를"}, {"캡슐이", "소환서가"},
			{"캡슐은", "소환서는"}, {"캡슐과", "소환서와"}, {"캡슐", "소환서"}, {"테이밍 소환서", "이차원 소환서"},
			{"테이머", "소환사"}, {"동료", "소환수"} };
	private static final String[][] REWORD_EN = {
			{"Taming Capsule", "Summoning Tome"}, {"taming capsule", "summoning tome"}, {"capsule", "tome"}, {"Capsule", "Tome"},
			{"Tamer", "Summoner"}, {"tamer", "summoner"}, {"partner", "summon"}, {"Partner", "Summon"} };

	//전직 특성에 나오는 전직 이름 (특성 문구에만)
	private static final String[][] REWORD_TALENT = {
			{"무리 지휘관이", "군세의 소환사가"}, {"지휘관의", "계약의 소환사의"}, {"큰 무리", "큰 군세"}, {"무리 사냥", "군세의 사냥"}, {"무리의 사기", "군세의 사기"},
			{"Packmaster", "Legion Summoner"}, {"Commander", "Pact Summoner"}, {"Larger Pack", "Larger Legion"}, {"Pack Hunt", "Legion Hunt"}, {"Pack Morale", "Legion Morale"} };

	//지금 보는 화면이 소환사인지: 영웅 선택 화면에서는 고른 모습, 게임 안에서는 지금 영웅
	private static boolean summonerView(){
		if (lookOverride != null) return lookOverride && GamesInProgress.selectedClass == HeroClass.TAMER;
		return isSummoner( Dungeon.hero );
	}

	//기사단장·마도사: 원래 직업의 갑옷 능력을 함께 쓰는 자리에서만 이름을 바꿔 보여 줌
	private static final String[] ARMOR_KEYS = { "actors.hero.abilities.warrior.", "actors.hero.abilities.mage.", "actors.hero.talent.", "items.armor.warriorarmor.", "items.armor.magearmor.", "items.quest.escapecrystal.leaving_seal" };
	private static final String[][] KNIGHT_WORDS = { {"전사는", "기사단장은"}, {"전사가", "기사단장이"}, {"전사를", "기사단장을"}, {"전사와", "기사단장과"}, {"전사로", "기사단장으로"}, {"전사", "기사단장"}, {"부러진 인장", "완전한 인장"}, {"Warrior", "Knight Commander"}, {"broken seal", "complete seal"} };
	private static final String[][] MAGUS_WORDS = { {"마법사", "마도사"}, {"Mage", "Magus"} };

	//마스터: 도박사의 갑옷 능력을 함께 쓰므로 그 설명에서만 이름을 바꿔 보여 줌 (12-30, 사용자 요청)
	private static final String[][] MASTER_WORDS = { {"도박사", "마스터"}, {"The Gambler", "The Master"}, {"the Gambler", "the Master"}, {"The gambler", "The Master"}, {"the gambler", "the Master"}, {"Gambler", "Master"} };

	//유물수집가: 도적에게서 빌린 갑옷 능력의 설명에서 이름을 바꿔 보여 줌 (12-30)
	private static final String[][] COLLECTOR_WORDS = { {"도적은", "유물수집가는"}, {"도적이", "유물수집가가"}, {"도적을", "유물수집가를"}, {"도적과", "유물수집가와"}, {"도적으로", "유물수집가로"}, {"도적", "유물수집가"}, {"Rogue", "Collector"} };

	private static boolean collectorView(){
		if (lookOverride != null) return GamesInProgress.selectedClass == HeroClass.COLLECTOR;
		return Dungeon.hero != null && Dungeon.hero.heroClass == HeroClass.COLLECTOR;
	}

	private static boolean view( HeroClass cls ){
		if (lookOverride != null) return lookOverride && GamesInProgress.selectedClass == cls;
		return Dungeon.hero != null && Dungeon.hero.another && Dungeon.hero.heroClass == cls;
	}

	//영웅 갑옷을 다른 직업에게서 빌려 입는 영웅 (테이머·소환사 ← 전사, 유물수집가·도박사·마스터 ← 도적): 설명의 직업 이름을 자기 것으로
	private static String borrowedArmor( String key, String value ){
		Hero h = Dungeon.hero;
		if (h == null || h.heroClass == null || !(key.equals( "items.armor.warriorarmor.desc" ) || key.equals( "items.armor.roguearmor.desc" ))) return value;
		if (h.heroClass != HeroClass.TAMER && h.heroClass != HeroClass.COLLECTOR && h.heroClass != HeroClass.GAMBLER) return value;
		String t = h.another && supported( h.heroClass ) ? title( h.heroClass ) : h.heroClass.title();
		return value.replace( "전사는", t + "는" ).replace( "도적은", t + "는" ).replace( "the Warrior", "the " + Messages.titleCase( t ) ).replace( "the Rogue", "the " + Messages.titleCase( t ) );
	}

	public static String reword( String key, String value ){
		if (value == null) return value;
		value = borrowedArmor( key, value );
		for (String k : ARMOR_KEYS) if (key.startsWith( k )){
			if (view( HeroClass.WARRIOR )) for (String[] r : KNIGHT_WORDS) value = value.replace( r[0], r[1] );
			else if (view( HeroClass.MAGE )) for (String[] r : MAGUS_WORDS) value = value.replace( r[0], r[1] );
			break;
		}
		if (key.startsWith( "actors.hero.abilities.gambler." ) && view( HeroClass.GAMBLER )) for (String[] r : MASTER_WORDS) value = value.replace( r[0], r[1] );
		if (key.startsWith( "actors.hero.abilities.rogue." ) && collectorView()) for (String[] r : COLLECTOR_WORDS) value = value.replace( r[0], r[1] );
		if (!summonerView()) return value;
		//5성 소환수의 대사와 이야기는 그대로 (옛 '동료'가 '소환수'로 바뀌지 않게)
		if (key.startsWith( "actors.mobs.summons.legendvoice." )) return value;
		boolean hit = false;
		for (String k : REWORD_KEYS) if (key.startsWith( k )) { hit = true; break; }
		if (!hit && key.startsWith( "actors.hero.talent." )
				&& (lookOverride != null
					|| com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon.scene() instanceof com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene)){
			hit = true;
			for (String[] r : REWORD_TALENT) value = value.replace( r[0], r[1] );
		}
		if (!hit) return value;
		for (String[] r : REWORD_KO) value = value.replace( r[0], r[1] );
		for (String[] r : REWORD_EN) value = value.replace( r[0], r[1] );
		return value;
	}

	//새 판을 시작할 때 (Dungeon.init, 영웅이 만들어진 뒤)
	public static void onGameStart( Hero hero ){
		hero.another = selected && supported( hero.heroClass );
		if (isMaster( hero )){
			//마스터: 뽑기를 처음부터 가지고 시작
			Buff.affect( hero, LuckyChips.class ).welcomeMaster();
			//특성은 마스터 것으로
			for (java.util.LinkedHashMap<com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent, Integer> tier : hero.talents) tier.clear();
			com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.initClassTalents( hero );
			//도박사의 카드덱·트럼프 덱 대신 망가진 카드덱 ("마스터는 오래전 운명을 져버렸다.")
			//(게임을 시작하기 전이라 장착 해제 대신 손에서 치우고 충전 버프만 뗌)
			for (Buff b : hero.buffs()){
				if (b instanceof com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck.DeckRecharge) b.detach();
			}
			for (com.shatteredpixel.shatteredpixeldungeon.items.Item it : new java.util.ArrayList<>( hero.belongings.backpack.items )){
				if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck
						|| it instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.TrumpDeck){
					it.detachAll( hero.belongings.backpack );
				}
			}
			hero.belongings.artifact = null;
			com.shatteredpixel.shatteredpixeldungeon.items.BrokenDeck deck = new com.shatteredpixel.shatteredpixeldungeon.items.BrokenDeck();
			deck.identify().collect( hero.belongings.backpack );
			Dungeon.quickslot.clearSlot( 0 );
			Dungeon.quickslot.clearSlot( 1 );
			Dungeon.quickslot.setSlot( 0, deck );
			Buff.affect( hero, com.shatteredpixel.shatteredpixeldungeon.items.BrokenDeck.Recharge.class );
			//뽑기 장비를 담을 장비 가방
			com.shatteredpixel.shatteredpixeldungeon.items.bags.GearCase.grant( hero );
		}
		if (isKnight( hero )){
			resetTalents( hero );
			//부러진 인장 대신 완전한 인장 (게임을 시작하기 전이라 갑옷에 바로 붙임)
			if (hero.belongings.armor != null){
				hero.belongings.armor.affixSeal( new com.shatteredpixel.shatteredpixeldungeon.items.CompleteSeal() );
				com.shatteredpixel.shatteredpixeldungeon.journal.Catalog.setSeen( com.shatteredpixel.shatteredpixeldungeon.items.CompleteSeal.class );
			}
			com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal.WarriorShield old = hero.buff( com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal.WarriorShield.class );
			if (old != null) old.detach();
			Buff.affect( hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.KnightGuard.class ).refill( 99 );
			Buff.affect( hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship.class );
		}
		if (isMagus( hero )){
			resetTalents( hero );
			//마법사의 지팡이 대신 마도서 (무기 칸)
			for (Buff b : hero.buffs()){
				if (b instanceof com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand.Charger) b.detach();
			}
			if (hero.belongings.weapon != null) Dungeon.quickslot.clearItem( hero.belongings.weapon );
			com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome tome = new com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome();
			tome.identify();
			hero.belongings.weapon = tome;
			Dungeon.quickslot.setSlot( 0, tome );
			Buff.affect( hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana.class ).fill();
		}
		if (isSummoner( hero )){
			//소환사: 테이밍 캡슐·탐험가의 도구가방 대신 전용 유물 『이차원 소환서』(소환수 저장 — 담는 수 제한 없음)와 소환 주문서 한 장
			stripTamerKit( hero );
			resetTalents( hero );   //특성도 소환사 것으로 (예전에는 저장했다 불러오기 전까지 테이머 특성이 보였음)
			com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonScroll scroll = new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonScroll();
			scroll.collect( hero.belongings.backpack );
			//『이차원 소환서』는 무기 (테이머의 장갑 대신 손에 듦)
			com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome tome = new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome();
			tome.identify();
			hero.belongings.weapon = tome;
			Dungeon.quickslot.setSlot( 0, tome );
			Dungeon.quickslot.setSlot( 1, scroll );
			//소환수에게 지시하는 전용 유물
			com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractSeal.grant( hero );
			Buff.affect( hero, com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault.VaultRest.class );
		}
	}

	//특성을 어나더 것으로 다시 채움
	private static void resetTalents( Hero hero ){
		for (java.util.LinkedHashMap<com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent, Integer> tier : hero.talents) tier.clear();
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.initClassTalents( hero );
	}

	//소환사에게서 테이머의 도구(테이밍 캡슐·탐험가의 도구가방·쓰러진 기운)를 치움. 돌려줌: 치운 캡슐(없으면 null)
	private static com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule stripTamerKit( Hero hero ){
		com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule old = null;
		for (com.shatteredpixel.shatteredpixeldungeon.items.Item it : new java.util.ArrayList<>( hero.belongings.backpack.items )){
			if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule
					&& !(it instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault)){
				old = (com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule) it;
				it.detachAll( hero.belongings.backpack );
				Dungeon.quickslot.clearItem( it );
			} else if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.ExplorerToolbag){
				it.detachAll( hero.belongings.backpack );
				Dungeon.quickslot.clearItem( it );
			}
		}
		for (Buff b : hero.buffs()){
			if (b instanceof com.shatteredpixel.shatteredpixeldungeon.items.ExplorerToolbag.Refill
					|| b instanceof com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner.Remnants) b.detach();
		}
		return old;
	}

	//저장을 불러온 뒤 (Dungeon.loadGame): 예전 판 소환사 — 테이밍 캡슐·소환수 책 아이템 속 소환수를 『이차원 소환서』로 옮기고 도구가방을 치움
	public static void onLoad( Hero hero ){
		com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LiquidGold.grant( hero );   //예전에 시작한 유물수집가에게도 액체 황금을
		if (!isSummoner( hero )) return;
		//12-24: 두 번째 전직을 없앰 → 군세의 소환사로, 지시는 계약의 인장으로
		dropPactSummoner( hero );
		com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractSeal.grant( hero );
		//소환서 속 휴식 (예전 저장에는 없음)
		Buff.affect( hero, com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonVault.VaultRest.class );
		//가방을 잃은 동안에는 소환서를 못 찾아 새로 만들게 되므로 옮기기를 미룸
		if (hero.belongings.lostInventory()) return;
		//12-22 아침: 예전 유물 『이차원 소환서』(ContractRing) → 무기 SummonTome
		migrateTome( hero );
		//소환수 체력 공식이 바뀌면 불러올 때 바로 맞춤
		com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule vc = com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.get();
		if (vc != null) vc.refreshPartners();
		com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome ring = com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome.held( hero );
		java.util.ArrayList<com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule> olds = new java.util.ArrayList<>();
		int slot = -1;
		for (com.shatteredpixel.shatteredpixeldungeon.items.Item it : hero.belongings.backpack){
			if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule){
				olds.add( (com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule) it );
				if (slot < 0) slot = Dungeon.quickslot.getSlot( it );
			}
		}
		boolean hadBag = hero.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.ExplorerToolbag.class ) != null;
		//12-22 밤: 가방의 시공의 결정은 소환서 안으로
		if (ring != null) ring.absorbCrystals( hero );
		if (olds.isEmpty() && !hadBag && ring != null) return;
		stripTamerKit( hero );
		if (ring == null){
			ring = new com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome();
			ring.identify();
			if (!ring.collect( hero.belongings.backpack )) Dungeon.level.drop( ring, hero.pos );
		}
		for (com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule c : olds){
			int up = Math.max( 0, c.level() - ring.level() );
			ring.vault().takeFrom( c );
			for (int u = 0; u < up; u++) ring.upgrade();
			ring.vault().level( ring.level() );
			c.detachAll( hero.belongings.backpack );
			Dungeon.quickslot.clearItem( c );
		}
		if (slot >= 0) Dungeon.quickslot.setSlot( slot, ring );
	}

	//예전 저장의 '계약의 소환사'(COMMANDER) → '군세의 소환사'(PACKMASTER). 전직 특성에 쓴 점수는 돌려받아 새 특성에 다시 씀
	private static void dropPactSummoner( Hero hero ){
		if (hero.subClass != com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.COMMANDER) return;
		hero.subClass = com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.PACKMASTER;
		com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CommandOrders co = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CommandOrders.get( hero );
		if (co != null) co.detach();
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent[][] swap = {
				{ com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.SIGNATURE_DRILL, com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.LARGER_PACK },
				{ com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.QUICK_COMMAND, com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_HUNT },
				{ com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.STEADY_GUARD, com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.PACK_MORALE } };
		for (java.util.LinkedHashMap<com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent, Integer> tier : hero.talents){
			for (com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent[] s : swap){
				if (tier.remove( s[0] ) != null && !tier.containsKey( s[1] )) tier.put( s[1], 0 );
			}
		}
	}

	private static void migrateTome( Hero hero ){
		com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractRing old = hero.belongings.getItem( com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractRing.class );
		if (old == null) return;
		int slot = Dungeon.quickslot.getSlot( old );
		if (hero.belongings.artifact == old) hero.belongings.artifact = null;
		else if (hero.belongings.misc == old) hero.belongings.misc = null;
		else old.detachAll( hero.belongings.backpack );
		for (Buff b : hero.buffs()){
			if (b instanceof com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractRing.Pact) b.detach();
		}
		Dungeon.quickslot.clearItem( old );
		com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome tome = com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome.from( old );
		if (hero.belongings.weapon == null){
			hero.belongings.weapon = tome;
		} else if (!tome.collect( hero.belongings.backpack )){
			Dungeon.level.drop( tome, hero.pos );
		}
		if (slot >= 0) Dungeon.quickslot.setSlot( slot, tome );
	}

	//기록·이어하기 칸의 영웅 아이콘 빛깔 (어나더)
	public static void tintIcon( com.watabou.noosa.Image icon, HeroClass cls ){
		if (cls == HeroClass.TAMER) icon.hardlight( 0.55f, 0.75f, 1.6f );   //소환사: 남색
		else if (cls == HeroClass.WARRIOR) icon.hardlight( 0.6f, 1.3f, 1.2f );   //기사단장: 청록
		else if (cls == HeroClass.MAGE) icon.hardlight( 0.8f, 1f, 1.6f );        //마도사: 감청
		else icon.hardlight( 1.6f, 1.3f, 0.5f );                            //마스터: 금빛
	}
}
