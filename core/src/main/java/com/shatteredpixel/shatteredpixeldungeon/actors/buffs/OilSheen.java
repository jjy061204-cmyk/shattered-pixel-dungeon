/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 자객: 들고 있는 무기에 발린 기름을 버프 칸에 보여 줌 (남은 횟수·기름 빛깔). 효과는 무기에 저장된 items/BladeOil이 냄
 */
package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.BladeOil;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.noosa.Image;

public class OilSheen extends Buff {

	public static final int ICON = 116;      //buffs.png·large_buffs.png (tools/art-src/cutthroat/art.py)

	{
		type = buffType.POSITIVE;
	}

	protected int index(){ return 0; }

	private BladeOil oil(){
		MeleeWeapon w = target instanceof Hero ? BladeOil.weapon( (Hero) target ) : null;
		return w == null || w.coats.size() <= index() ? null : w.coats.get( index() );
	}

	//무기를 바꾸거나 벗으면 사라짐 (다시 들면 MeleeWeapon.activate가 붙임)
	@Override
	public boolean act() {
		if (oil() == null) detach();
		else spend( TICK );
		return true;
	}

	@Override
	public int icon() { return oil() == null ? com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator.NONE : ICON; }

	@Override
	public void tintIcon( Image icon ) {
		BladeOil o = oil();
		if (o != null) icon.hardlight( o.kind.color );
	}

	@Override
	public float iconFadePercent() {
		BladeOil o = oil();
		return o == null ? 0 : Math.max( 0, 1f - o.left / (float) BladeOil.hits( (Hero) target, o.kind, o.plant ) );
	}

	@Override
	public String iconTextDisplay() {
		BladeOil o = oil();
		return o == null ? "" : Integer.toString( o.left );
	}

	@Override
	public String name() {
		BladeOil o = oil();
		return o == null ? Messages.get( OilSheen.class, "name" ) : Messages.capitalize( o.title() );
	}

	@Override
	public String desc() {
		BladeOil o = oil();
		if (o == null) return "";
		String d = Messages.get( OilSheen.class, "desc", BladeOil.weapon( (Hero) target ).name(), o.desc( (Hero) target ), o.left );
		if (index() > 0 && BladeOil.secondPower( (Hero) target ) < 1f) d += "\n\n" + Messages.get( OilSheen.class, "second", Math.round( 100 * BladeOil.secondPower( (Hero) target ) ) );
		return d;
	}

	//겹쳐 바른 둘째 것
	public static class Second extends OilSheen {
		@Override
		protected int index(){ return 1; }
	}
}
