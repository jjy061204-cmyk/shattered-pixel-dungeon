/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 자객: 근접 무기에 발라 둔 것 하나 (기름 + 씨앗, 맨 기름, 구의 점액). 무기에 저장되고 맞힐 때마다 한 번씩 닳음
 *  - 짐승 기름은 15회, 식물 기름은 10회지만 효과 1.5배, 구의 점액은 기름 없이 50회
 *  - 기습으로 맞히면 효과 두 배. 씨앗의 효과는 다트보다 약함 (한 번이 아니라 여러 번 맞히므로)
 *  - 바르는 곳은 windows/WndOilKit, 기름은 items/OilKit 안에 담김
 */
package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Electricity;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corrosion;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LostInventory;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.OilSheen;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.GooBlob;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.CleansingDart;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.DisplacingDart;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.HolyDart;
import com.shatteredpixel.shatteredpixeldungeon.levels.DragonRuinsLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.plants.Blindweed;
import com.shatteredpixel.shatteredpixeldungeon.plants.Earthroot;
import com.shatteredpixel.shatteredpixeldungeon.plants.Fadeleaf;
import com.shatteredpixel.shatteredpixeldungeon.plants.Firebloom;
import com.shatteredpixel.shatteredpixeldungeon.plants.Icecap;
import com.shatteredpixel.shatteredpixeldungeon.plants.Mageroyal;
import com.shatteredpixel.shatteredpixeldungeon.plants.Rotberry;
import com.shatteredpixel.shatteredpixeldungeon.plants.Sorrowmoss;
import com.shatteredpixel.shatteredpixeldungeon.plants.Starflower;
import com.shatteredpixel.shatteredpixeldungeon.plants.Stormvine;
import com.shatteredpixel.shatteredpixeldungeon.plants.Sungrass;
import com.shatteredpixel.shatteredpixeldungeon.plants.Swiftthistle;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundlable;
import com.watabou.utils.Bundle;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;
import java.util.ArrayList;

public class BladeOil implements Bundlable {

	public static final int ANIMAL_HITS = 15, PLANT_HITS = 10, GOO_HITS = 50;
	public static final float PLANT_POWER = 1.5f, SURPRISE = 2f;

	//섞는 것 (맨 기름은 섞는 것 없음, 구의 점액은 기름 없음)과 빛깔
	public enum Kind {
		PLAIN( null, 0xF0C860 ),
		FIRE( Firebloom.Seed.class, 0xFF7830 ),
		FROST( Icecap.Seed.class, 0x78D0FF ),
		VENOM( Sorrowmoss.Seed.class, 0xB060E8 ),
		SHOCK( Stormvine.Seed.class, 0x8098FF ),
		NUMB( Earthroot.Seed.class, 0xD8A850 ),
		BLIND( Blindweed.Seed.class, 0xE8E8E8 ),
		LAME( Swiftthistle.Seed.class, 0xF0F050 ),
		VANISH( Fadeleaf.Seed.class, 0x50E0B0 ),
		CLEANSE( Mageroyal.Seed.class, 0xF078D0 ),
		HOLY( Starflower.Seed.class, 0xFFF0A0 ),
		MEND( Sungrass.Seed.class, 0x70F070 ),
		ROT( Rotberry.Seed.class, 0xE04050 ),
		GOO( GooBlob.class, 0xB8A4DC );

		public final Class<? extends Item> source;
		public final int color;

		Kind( Class<? extends Item> source, int color ){
			this.source = source;
			this.color = color;
		}

		public static Kind of( Item item ){
			if (item == null) return null;
			for (Kind k : values()) if (k.source == item.getClass()) return k;
			return null;
		}

		public String title(){ return Messages.get( BladeOil.class, name().toLowerCase( java.util.Locale.ENGLISH ) ); }
	}

	public Kind kind = Kind.PLAIN;
	public boolean plant = false;
	public int left = 0;

	public BladeOil(){}

	public BladeOil( Kind kind, boolean plant, int left ){
		this.kind = kind;
		this.plant = plant;
		this.left = left;
	}

	//몇 번 맞힐 수 있는지 (끈끈한 배합: 기름을 쓴 것만 +30/60/90%)
	public static int hits( Hero hero, Kind kind, boolean plant ){
		if (kind == Kind.GOO) return GOO_HITS;
		return Math.round( (plant ? PLANT_HITS : ANIMAL_HITS) * (1f + 0.3f * (hero == null ? 0 : hero.pointsInTalent( Talent.CLINGING_BLEND ))) );
	}

	//한 무기에 겹쳐 바를 수 있는 수와, 둘째 것의 세기 (겹쳐 바르기: 50/75/100%)
	public static int slots( Hero hero ){
		return hero != null && hero.hasTalent( Talent.LAYERED_COAT ) ? 2 : 1;
	}

	public static float secondPower( Hero hero ){
		return hero == null ? 0.5f : 0.25f + 0.25f * Math.max( 1, hero.pointsInTalent( Talent.LAYERED_COAT ) );
	}

	public static MeleeWeapon weapon( Hero hero ){
		return hero != null && hero.belongings.weapon instanceof MeleeWeapon ? (MeleeWeapon) hero.belongings.weapon : null;
	}

	// ── 바르기 ──

	//새로 바르면 지워질 것 (같은 것을 바르면 새로 채워지므로 없음)
	public static BladeOil replaced( Hero hero, MeleeWeapon w, Kind kind ){
		if (w == null || w.coats.size() < slots( hero )) return null;
		BladeOil least = null;
		for (BladeOil c : w.coats){
			if (c.kind == kind) return null;
			if (least == null || c.left < least.left) least = c;
		}
		return least;
	}

	public static void coat( Hero hero, MeleeWeapon w, Kind kind, boolean plant ){
		BladeOil fresh = new BladeOil( kind, plant && kind != Kind.GOO, hits( hero, kind, plant ) );
		for (int i = 0; i < w.coats.size(); i++){
			if (w.coats.get( i ).kind == kind){
				w.coats.set( i, fresh );
				refresh( hero );
				return;
			}
		}
		BladeOil out = replaced( hero, w, kind );
		if (out != null) w.coats.remove( out );
		w.coats.add( fresh );
		refresh( hero );
	}

	//버프 칸에 남은 횟수를 보여 줌 (겹쳐 바르면 둘)
	public static void refresh( Hero hero ){
		if (hero == null || !hero.isAlive()) return;
		MeleeWeapon w = weapon( hero );
		int n = w == null ? 0 : w.coats.size();
		show( hero, OilSheen.class, n > 0 );
		show( hero, OilSheen.Second.class, n > 1 );
	}

	private static void show( Hero hero, Class<? extends OilSheen> cls, boolean on ){
		OilSheen b = hero.buff( cls );
		if (on && b == null) Buff.affect( hero, cls );
		else if (!on && b != null) b.detach();
	}

	// ── 맞힐 때 (Hero.attackProc) ──

	public static int onAttack( Hero hero, Char enemy, int damage, KindOfWeapon wep ){
		if (!(wep instanceof MeleeWeapon)) return damage;
		MeleeWeapon w = (MeleeWeapon) wep;
		if (!w.coats.isEmpty()){
			boolean surprise = enemy instanceof Mob && ((Mob) enemy).surprisedBy( hero );
			for (int i = 0; i < w.coats.size(); i++){
				BladeOil c = w.coats.get( i );
				float p = (c.plant ? PLANT_POWER : 1f) * (surprise ? SURPRISE : 1f) * (i > 0 ? secondPower( hero ) : 1f);
				if (enemy.isAlive()) damage = c.hit( hero, enemy, damage, p );
				c.left--;
			}
			for (int i = w.coats.size() - 1; i >= 0; i--){
				if (w.coats.get( i ).left <= 0) GLog.w( Messages.get( BladeOil.class, "worn_off", w.coats.remove( i ).kind.title() ) );
			}
			refresh( hero );
		}
		//벌어진 상처: 해로운 효과에 걸린 적에게 더 큰 피해
		int wounds = hero.subClass == HeroSubClass.CUTTHROAT ? hero.pointsInTalent( Talent.OPEN_WOUNDS ) : 0;
		if (wounds > 0){
			for (Buff b : enemy.buffs()){
				if (b.type == Buff.buffType.NEGATIVE){
					damage = Math.round( damage * (1f + 0.06f * wounds) );
					break;
				}
			}
		}
		return damage;
	}

	private int hit( Hero hero, Char enemy, int damage, float p ){
		int depth = Dungeon.scalingDepth();
		if (enemy.sprite != null && enemy.sprite.visible) Splash.at( enemy.sprite.center(), kind.color, 4 );
		switch (kind){
			case PLAIN:
				return Math.round( damage * (1f + 0.1f * p) );
			case FIRE:
				Buff.affect( enemy, Burning.class ).reignite( enemy, 3f * p );
				break;
			case FROST:
				Buff.prolong( enemy, Chill.class, (Dungeon.level.water[enemy.pos] ? 5f : 3f) * p );
				break;
			case VENOM:
				Buff.affect( enemy, Poison.class ).set( (3f + depth / 4f) * p );
				break;
			case SHOCK:
				enemy.damage( Math.max( 1, Math.round( Random.NormalIntRange( 2 + depth / 8, 4 + depth / 5 ) * p ) ), new Electricity() );
				spark( enemy.sprite );
				break;
			case NUMB:   //이미 마비된 적은 다시 걸지 않음 (마비된 적은 늘 기습으로 맞으므로)
				if (enemy.buff( Paralysis.class ) == null && Random.Float() < 0.2f * p) Buff.prolong( enemy, Paralysis.class, 2f );
				break;
			case BLIND:
				Buff.prolong( enemy, Blindness.class, 3f * p );
				break;
			case LAME:
				Buff.prolong( enemy, Cripple.class, 3f * p );
				if (Random.Float() < 0.2f * p) Buff.prolong( hero, Adrenaline.class, 3f );
				break;
			case VANISH:
				if (!Char.hasProp( enemy, Char.Property.BOSS ) && !Char.hasProp( enemy, Char.Property.MINIBOSS ) && Random.Float() < 0.25f * p){
					DisplacingDart.displace( hero, enemy );
				}
				break;
			case CLEANSE:
				CleansingDart.strip( hero, enemy );
				if (Random.Float() < 0.25f * p) washOne( hero );
				break;
			case HOLY:
				if (Char.hasProp( enemy, Char.Property.UNDEAD ) || Char.hasProp( enemy, Char.Property.DEMONIC )){
					if (enemy.sprite != null) enemy.sprite.emitter().start( ShadowParticle.UP, 0.05f, 6 );
					enemy.damage( Math.round( Random.NormalIntRange( 4 + depth / 5, 8 + depth / 4 ) * p ), new HolyDart() );
				} else if (Random.Float() < 0.2f * p) Buff.prolong( hero, Bless.class, 4f );
				break;
			case MEND:
				int heal = Math.min( hero.HT - hero.HP, Math.round( (1f + hero.HT * 0.02f) * p ) );
				if (heal > 0 && !DragonRuinsLevel.noHeal( hero )){
					hero.HP += heal;
					hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				}
				break;
			case ROT:
				Buff.affect( enemy, Corrosion.class ).set( 1f + 2f * p, 1 + depth / 6 );
				break;
			case GOO:
				Buff.affect( enemy, Ooze.class ).atLeast( 5f * p );
				break;
		}
		return damage;
	}

	private static void spark( CharSprite s ){
		if (s == null || s.parent == null || !s.visible) return;
		ArrayList<Lightning.Arc> arcs = new ArrayList<>();
		arcs.add( new Lightning.Arc( new PointF( s.bodyLeft(), s.bodyCenter().y ), new PointF( s.bodyLeft() + s.bodyWidth(), s.bodyCenter().y ) ) );
		s.parent.add( new Lightning( arcs, null ) );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.5f, 1.2f );
	}

	//자객의 해로운 효과 하나를 씻음
	//해로운 효과 하나를 씻음 (사인검도 씀)
	public static void washOne( Char hero ){
		for (Buff b : hero.buffs()){
			if (b.type == Buff.buffType.NEGATIVE && !(b instanceof AllyBuff) && !(b instanceof LostInventory)){
				b.detach();
				return;
			}
		}
	}

	// ── 보이는 글 ──

	public String title(){ return kind.title(); }

	//한 번 맞힐 때의 효과 (기름의 세기만 반영, 기습은 따로 안내)
	public static String effect( Hero hero, Kind kind, boolean plant ){
		float p = plant && kind != Kind.GOO ? PLANT_POWER : 1f;
		int depth = Dungeon.scalingDepth();
		String key = kind.name().toLowerCase( java.util.Locale.ENGLISH ) + "_desc";
		switch (kind){
			case PLAIN:  return Messages.get( BladeOil.class, key, pct( 0.1f * p ) );
			case FIRE: case FROST: case BLIND: return Messages.get( BladeOil.class, key, turns( 3f * p ) );
			case VENOM:  return Messages.get( BladeOil.class, key, turns( (3f + depth / 4f) * p ) );
			case SHOCK:  return Messages.get( BladeOil.class, key, Math.round( (2 + depth / 8) * p ), Math.round( (4 + depth / 5) * p ) );
			case NUMB:   return Messages.get( BladeOil.class, key, pct( 0.2f * p ) );
			case LAME:   return Messages.get( BladeOil.class, key, turns( 3f * p ), pct( 0.2f * p ) );
			case VANISH: case CLEANSE: return Messages.get( BladeOil.class, key, pct( 0.25f * p ) );
			case HOLY:   return Messages.get( BladeOil.class, key, Math.round( (4 + depth / 5) * p ), Math.round( (8 + depth / 4) * p ), pct( 0.2f * p ) );
			case MEND:   return Messages.get( BladeOil.class, key, Math.round( (1f + (hero == null ? 20 : hero.HT) * 0.02f) * p ) );
			case ROT:    return Messages.get( BladeOil.class, key, turns( 1f + 2f * p ) );
			case GOO: default: return Messages.get( BladeOil.class, key, turns( 5f * p ) );
		}
	}

	private static String pct( float f ){ return Integer.toString( Math.round( 100 * f ) ); }
	private static String turns( float f ){ return Messages.decimalFormat( "#.#", f ); }

	public String desc( Hero hero ){ return effect( hero, kind, plant ); }

	private static final String KIND = "kind", PLANT = "plant", LEFT = "left";

	@Override
	public void storeInBundle( Bundle bundle ) {
		bundle.put( KIND, kind );
		bundle.put( PLANT, plant );
		bundle.put( LEFT, left );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		kind = bundle.getEnum( KIND, Kind.class );
		plant = bundle.getBoolean( PLANT );
		left = bundle.getInt( LEFT );
	}
}
